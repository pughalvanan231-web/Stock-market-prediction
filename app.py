"""
Stock Trend Analysis Dashboard
Flask Backend Application
"""

from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import json
import math
import numpy as np

# Import our analysis modules
from data import fetch_stock_data, STOCK_SYMBOLS, get_stock_info
from analysis import (
    calculate_moving_averages, calculate_daily_returns, detect_trend,
    calculate_volatility, calculate_rsi, simple_prediction,
    calculate_summary_statistics
)
from utils import format_large_number, calculate_portfolio_metrics, get_date_range_preset

def clean_for_json(data):
    """Recursively clean data for JSON serialization"""
    if isinstance(data, dict):
        return {k: clean_for_json(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [clean_for_json(item) for item in data]
    elif isinstance(data, float):
        if math.isnan(data) or math.isinf(data):
            return None
        return data
    elif isinstance(data, np.integer):
        return int(data)
    elif isinstance(data, np.floating):
        if np.isnan(data) or np.isinf(data):
            return None
        return float(data)
    elif isinstance(data, np.ndarray):
        return clean_for_json(data.tolist())
    return data

app = Flask(__name__)

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html', stocks=STOCK_SYMBOLS)

@app.route('/api/stocks')
def get_stocks():
    """Get list of available stocks"""
    return jsonify(STOCK_SYMBOLS)

@app.route('/api/stock-data')
def get_stock_data_api():
    """Fetch stock data with analysis"""
    symbol = request.args.get('symbol', 'AAPL')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Parse dates or use defaults
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
    else:
        start_date = datetime.now() - timedelta(days=365)
    
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d')
    else:
        end_date = datetime.now()
    
    # Validate symbol
    if symbol not in STOCK_SYMBOLS:
        return jsonify({'error': f'Invalid stock symbol: {symbol}'}), 400
    
    # Fetch data
    df = fetch_stock_data(symbol, start_date, end_date)
    
    if df is None:
        return jsonify({
            'error': f'No data available for {symbol}. The stock may be delisted, have no trading data for the selected period, or there may be a connection issue with Yahoo Finance.',
            'symbol': symbol,
            'company': STOCK_SYMBOLS.get(symbol, 'Unknown')
        }), 400
    
    # Calculate indicators
    ma_short = int(request.args.get('ma_short', 20))
    ma_medium = int(request.args.get('ma_medium', 50))
    ma_long = int(request.args.get('ma_long', 200))
    
    df = calculate_moving_averages(df, [ma_short, ma_medium, ma_long])
    df = calculate_daily_returns(df)
    df['RSI'] = calculate_rsi(df)
    
    # Get stock info
    stock_info = get_stock_info(symbol)
    
    # Detect trend
    trend_info = detect_trend(df)
    
    # Prepare chart data
    chart_data = {
        'dates': df['Date'].dt.strftime('%Y-%m-%d').tolist(),
        'open': df['Open'].tolist(),
        'high': df['High'].tolist(),
        'low': df['Low'].tolist(),
        'close': df['Close'].tolist(),
        'volume': df['Volume'].tolist(),
        f'ma_{ma_short}': df[f'MA_{ma_short}'].tolist(),
        f'ma_{ma_medium}': df[f'MA_{ma_medium}'].tolist(),
        f'ma_{ma_long}': df[f'MA_{ma_long}'].tolist(),
        'rsi': df['RSI'].tolist()
    }
    
    # Current metrics
    current_price = float(df['Close'].iloc[-1])
    price_change = float(df['Daily_Return'].iloc[-1])
    volume = int(df['Volume'].iloc[-1])
    avg_volume = float(df['Volume'].mean())
    volatility = float(calculate_volatility(df))
    
    # Summary statistics
    stats = calculate_summary_statistics(df)
    
    # Moving average signal
    ma_short_val = float(df[f'MA_{ma_short}'].iloc[-1])
    ma_long_val = float(df[f'MA_{ma_long}'].iloc[-1])
    
    if ma_short_val > ma_long_val:
        ma_signal = {"signal": "Golden Cross", "type": "bullish", "icon": "🟢"}
    elif ma_short_val < ma_long_val:
        ma_signal = {"signal": "Death Cross", "type": "bearish", "icon": "🔴"}
    else:
        ma_signal = {"signal": "No Clear Signal", "type": "neutral", "icon": "⚪"}
    
    response_data = {
        'symbol': symbol,
        'company_name': STOCK_SYMBOLS.get(symbol, symbol),
        'sector': stock_info.get('sector', 'N/A') if stock_info else 'N/A',
        'current_price': current_price,
        'price_change': price_change,
        'volume': volume,
        'avg_volume': avg_volume,
        'volatility': volatility,
        'pe_ratio': stock_info.get('pe_ratio') if stock_info else None,
        'market_cap': stock_info.get('market_cap') if stock_info else None,
        'trend': trend_info,
        'ma_signal': ma_signal,
        'stats': {
            'mean_price': float(stats['mean_price']),
            'std_price': float(stats['std_price']),
            'min_price': float(stats['min_price']),
            'max_price': float(stats['max_price']),
            'mean_return': float(stats['mean_return']),
            'std_return': float(stats['std_return']),
            'total_return': float(stats['total_return'])
        },
        'chart_data': chart_data
    }
    return jsonify(clean_for_json(response_data))

@app.route('/api/predict')
def predict_price():
    """Get price predictions"""
    symbol = request.args.get('symbol', 'AAPL')
    days = int(request.args.get('days', 30))
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Parse dates
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
    else:
        start_date = datetime.now() - timedelta(days=365)
    
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d')
    else:
        end_date = datetime.now()
    
    # Fetch and prepare data
    df = fetch_stock_data(symbol, start_date, end_date)
    if df is None:
        return jsonify({'error': 'Failed to fetch data'}), 400
    
    # Make prediction
    prediction_result = simple_prediction(df, days)
    
    predictions_df = prediction_result['predictions']
    
    response_data = {
        'dates': predictions_df['Date'].dt.strftime('%Y-%m-%d').tolist(),
        'predicted_prices': predictions_df['Predicted_Price'].tolist(),
        'upper_bound': predictions_df['Upper_Bound'].tolist(),
        'lower_bound': predictions_df['Lower_Bound'].tolist(),
        'price_change': float(prediction_result['price_change']),
        'price_change_pct': float(prediction_result['price_change_pct'])
    }
    return jsonify(clean_for_json(response_data))

@app.route('/api/compare')
def compare_stocks():
    """Compare multiple stocks"""
    symbols = request.args.get('symbols', '').split(',')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not symbols or symbols[0] == '':
        return jsonify({'error': 'No symbols provided'}), 400
    
    # Parse dates
    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d')
    else:
        start_date = datetime.now() - timedelta(days=365)
    
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d')
    else:
        end_date = datetime.now()
    
    # Fetch data for all symbols
    stock_data = {}
    comparison_data = {}
    
    for symbol in symbols:
        df = fetch_stock_data(symbol, start_date, end_date)
        if df is not None:
            stock_data[symbol] = df
            # Calculate normalized prices
            normalized = (df['Close'] / df['Close'].iloc[0] * 100).tolist()
            comparison_data[symbol] = {
                'dates': df['Date'].dt.strftime('%Y-%m-%d').tolist(),
                'normalized': normalized,
                'prices': df['Close'].tolist()
            }
    
    # Calculate metrics
    metrics = calculate_portfolio_metrics(stock_data)
    
    # Calculate correlation
    returns_data = {}
    for symbol, df in stock_data.items():
        df = calculate_daily_returns(df)
        returns_data[symbol] = df.set_index('Date')['Daily_Return']
    
    import pandas as pd
    returns_df = pd.DataFrame(returns_data)
    correlation = returns_df.corr().to_dict()
    
    response_data = {
        'comparison_data': comparison_data,
        'metrics': metrics,
        'correlation': correlation
    }
    return jsonify(clean_for_json(response_data))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
