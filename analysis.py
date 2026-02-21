"""
Analysis module for stock trend calculations and predictions
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

def calculate_moving_averages(df, windows=[20, 50, 200]):
    """
    Calculate moving averages for specified windows
    
    Parameters:
    df (pandas.DataFrame): Stock data with 'Close' prices
    windows (list): List of moving average windows
    
    Returns:
    pandas.DataFrame: DataFrame with moving averages added
    """
    df = df.copy()
    
    for window in windows:
        df[f'MA_{window}'] = df['Close'].rolling(window=window).mean()
    
    return df

def calculate_daily_returns(df):
    """
    Calculate daily returns and related metrics
    
    Parameters:
    df (pandas.DataFrame): Stock data with 'Close' prices
    
    Returns:
    pandas.DataFrame: DataFrame with returns added
    """
    df = df.copy()
    
    # Daily returns
    df['Daily_Return'] = df['Close'].pct_change() * 100
    
    # Log returns
    df['Log_Return'] = np.log(df['Close'] / df['Close'].shift(1))
    
    # Cumulative returns
    df['Cumulative_Return'] = (1 + df['Daily_Return']/100).cumprod() - 1
    
    return df

def detect_trend(df, window=20):
    """
    Detect trend direction (uptrend, downtrend, or sideways)
    
    Parameters:
    df (pandas.DataFrame): Stock data with moving averages
    window (int): Window for trend detection
    
    Returns:
    str: Trend direction and color code
    """
    df = df.copy()
    
    # Calculate slope using linear regression
    if len(df) >= window:
        y = df['Close'].values[-window:]
        x = np.arange(len(y)).reshape(-1, 1)
        
        model = LinearRegression()
        model.fit(x, y)
        slope = model.coef_[0]
        
        # Calculate volatility
        volatility = df['Daily_Return'].std() if 'Daily_Return' in df else 0
        
        # Determine trend based on slope and volatility
        if slope > 0.1:
            trend = "UPTREND"
            color = "green"
            signal = "📈"
        elif slope < -0.1:
            trend = "DOWNTREND"
            color = "red"
            signal = "📉"
        else:
            # Check if it's sideways (low slope, high volatility)
            if volatility > 2:
                trend = "VOLATILE"
                color = "orange"
                signal = "⚡"
            else:
                trend = "SIDEWAYS"
                color = "gray"
                signal = "➡️"
        
        return {
            'trend': trend,
            'color': color,
            'signal': signal,
            'slope': slope,
            'volatility': volatility
        }
    
    return {
        'trend': "INSUFFICIENT DATA",
        'color': "gray",
        'signal': "⚠️",
        'slope': 0,
        'volatility': 0
    }

def calculate_volatility(df, window=20):
    """
    Calculate volatility (standard deviation of returns)
    
    Parameters:
    df (pandas.DataFrame): Stock data with returns
    
    Returns:
    float: Volatility measure
    """
    if 'Daily_Return' in df:
        # Annualized volatility
        daily_vol = df['Daily_Return'].std()
        annualized_vol = daily_vol * np.sqrt(252)
        return annualized_vol
    return 0

def calculate_rsi(df, periods=14):
    """
    Calculate Relative Strength Index (RSI)
    
    Parameters:
    df (pandas.DataFrame): Stock data with 'Close' prices
    
    Returns:
    pandas.Series: RSI values
    """
    df = df.copy()
    
    # Calculate price changes
    delta = df['Close'].diff()
    
    # Separate gains and losses
    gain = (delta.where(delta > 0, 0)).rolling(window=periods).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=periods).mean()
    
    # Calculate RS and RSI
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi

def simple_prediction(df, days_ahead=30):
    """
    Simple price prediction using linear regression
    
    Parameters:
    df (pandas.DataFrame): Stock data with 'Close' prices
    days_ahead (int): Number of days to predict
    
    Returns:
    dict: Prediction results
    """
    df = df.copy()
    
    # Prepare data for linear regression
    df = df.dropna()
    X = np.arange(len(df)).reshape(-1, 1)
    y = df['Close'].values
    
    # Fit linear regression
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict future values
    future_X = np.arange(len(df), len(df) + days_ahead).reshape(-1, 1)
    future_prices = model.predict(future_X)
    
    # Create future dates
    last_date = df['Date'].iloc[-1]
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=days_ahead)
    
    # Calculate confidence interval (simplified)
    residuals = y - model.predict(X)
    std_residuals = np.std(residuals)
    
    # Create prediction DataFrame
    prediction_df = pd.DataFrame({
        'Date': future_dates,
        'Predicted_Price': future_prices,
        'Lower_Bound': future_prices - 2 * std_residuals,
        'Upper_Bound': future_prices + 2 * std_residuals
    })
    
    # Calculate trend metrics
    price_change = future_prices[-1] - y[-1]
    price_change_pct = (price_change / y[-1]) * 100
    
    return {
        'predictions': prediction_df,
        'price_change': price_change,
        'price_change_pct': price_change_pct,
        'model': model,
        'std_residuals': std_residuals
    }

def calculate_summary_statistics(df):
    """
    Calculate summary statistics for the stock
    
    Parameters:
    df (pandas.DataFrame): Stock data
    
    Returns:
    dict: Summary statistics
    """
    stats = {}
    
    # Basic statistics
    stats['mean_price'] = df['Close'].mean()
    stats['std_price'] = df['Close'].std()
    stats['min_price'] = df['Close'].min()
    stats['max_price'] = df['Close'].max()
    stats['current_price'] = df['Close'].iloc[-1]
    
    # Returns statistics
    if 'Daily_Return' in df:
        stats['mean_return'] = df['Daily_Return'].mean()
        stats['std_return'] = df['Daily_Return'].std()
        stats['total_return'] = ((df['Close'].iloc[-1] / df['Close'].iloc[0]) - 1) * 100
    
    # Volume statistics
    stats['avg_volume'] = df['Volume'].mean()
    
    return stats