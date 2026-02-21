"""
Data fetching module using yfinance
Handles all stock data retrieval operations
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

# Popular stock symbols with their company names
STOCK_SYMBOLS = {
    # Technology Giants
    'AAPL': 'Apple Inc.',
    'MSFT': 'Microsoft Corporation',
    'GOOGL': 'Alphabet Inc. (Google)',
    'AMZN': 'Amazon.com Inc.',
    'META': 'Meta Platforms Inc.',
    'TSLA': 'Tesla Inc.',
    'NVDA': 'NVIDIA Corporation',
    'NFLX': 'Netflix Inc.',
    'ADBE': 'Adobe Inc.',
    'CRM': 'Salesforce Inc.',
    'ORCL': 'Oracle Corporation',
    'IBM': 'IBM Corporation',
    'INTC': 'Intel Corporation',
    'AMD': 'Advanced Micro Devices',
    'CSCO': 'Cisco Systems Inc.',
    'AVGO': 'Broadcom Inc.',
    'QCOM': 'Qualcomm Inc.',
    'TXN': 'Texas Instruments',
    'UBER': 'Uber Technologies Inc.',
    'LYFT': 'Lyft Inc.',
    'ABNB': 'Airbnb Inc.',
    'ZM': 'Zoom Video Communications',
    'SHOP': 'Shopify Inc.',
    'SQ': 'Block Inc. (Square)',
    'COIN': 'Coinbase Global Inc.',
    
    # Financial Services
    'JPM': 'JPMorgan Chase & Co.',
    'BAC': 'Bank of America Corp.',
    'WFC': 'Wells Fargo & Co.',
    'C': 'Citigroup Inc.',
    'GS': 'Goldman Sachs Group Inc.',
    'MS': 'Morgan Stanley',
    'V': 'Visa Inc.',
    'MA': 'Mastercard Inc.',
    'AXP': 'American Express Co.',
    'PYPL': 'PayPal Holdings Inc.',
    'BLK': 'BlackRock Inc.',
    'SPGI': 'S&P Global Inc.',
    
    # Healthcare & Pharmaceuticals
    'JNJ': 'Johnson & Johnson',
    'PFE': 'Pfizer Inc.',
    'MRK': 'Merck & Co. Inc.',
    'ABBV': 'AbbVie Inc.',
    'TMO': 'Thermo Fisher Scientific',
    'UNH': 'UnitedHealth Group Inc.',
    'LLY': 'Eli Lilly and Company',
    'ABT': 'Abbott Laboratories',
    'BMY': 'Bristol-Myers Squibb',
    'AMGN': 'Amgen Inc.',
    'GILD': 'Gilead Sciences Inc.',
    'REGN': 'Regeneron Pharmaceuticals',
    'VRTX': 'Vertex Pharmaceuticals',
    'MRNA': 'Moderna Inc.',
    
    # Consumer Goods & Retail
    'WMT': 'Walmart Inc.',
    'COST': 'Costco Wholesale Corp.',
    'HD': 'The Home Depot Inc.',
    'LOW': 'Lowe\'s Companies Inc.',
    'TGT': 'Target Corporation',
    'PG': 'Procter & Gamble Co.',
    'KO': 'The Coca-Cola Company',
    'PEP': 'PepsiCo Inc.',
    'MCD': 'McDonald\'s Corporation',
    'SBUX': 'Starbucks Corporation',
    'NKE': 'Nike Inc.',
    'LULU': 'Lululemon Athletica Inc.',
    'DIS': 'The Walt Disney Company',
    'CMCSA': 'Comcast Corporation',
    
    # Energy & Oil
    'XOM': 'Exxon Mobil Corporation',
    'CVX': 'Chevron Corporation',
    'COP': 'ConocoPhillips',
    'SLB': 'Schlumberger Limited',
    'OXY': 'Occidental Petroleum Corp.',
    'EOG': 'EOG Resources Inc.',
    
    # Automotive
    'F': 'Ford Motor Company',
    'GM': 'General Motors Company',
    'TM': 'Toyota Motor Corporation',
    'HMC': 'Honda Motor Co. Ltd.',
    'RACE': 'Ferrari N.V.',
    
    # Telecommunications
    'VZ': 'Verizon Communications Inc.',
    'T': 'AT&T Inc.',
    'TMUS': 'T-Mobile US Inc.',
    
    # Aerospace & Defense
    'BA': 'The Boeing Company',
    'LMT': 'Lockheed Martin Corporation',
    'RTX': 'Raytheon Technologies Corp.',
    'NOC': 'Northrop Grumman Corporation',
    'GD': 'General Dynamics Corporation',
    
    # Industrial
    'GE': 'General Electric Company',
    'HON': 'Honeywell International Inc.',
    'UPS': 'United Parcel Service Inc.',
    'FDX': 'FedEx Corporation',
    'CAT': 'Caterpillar Inc.',
    'DE': 'Deere & Company',
    
    # Real Estate (REITs)
    'AMT': 'American Tower Corporation',
    'PLD': 'Prologis Inc.',
    'CCI': 'Crown Castle International',
    
    # Entertainment & Media
    'SONY': 'Sony Group Corporation',
    'SPOT': 'Spotify Technology S.A.',
    'RBLX': 'Roblox Corporation',
    'EA': 'Electronic Arts Inc.',
    
    # Materials & Mining
    'LIN': 'Linde plc',
    'APD': 'Air Products and Chemicals',
    'NEM': 'Newmont Corporation',
    'FCX': 'Freeport-McMoRan Inc.',
    
    # Utilities
    'NEE': 'NextEra Energy Inc.',
    'DUK': 'Duke Energy Corporation',
    'SO': 'The Southern Company',
    
    # Chinese Companies (ADRs)
    'BABA': 'Alibaba Group Holding Ltd.',
    'JD': 'JD.com Inc.',
    'BIDU': 'Baidu Inc.',
    'NIO': 'NIO Inc.',
    'XPEV': 'XPeng Inc.',
    'LI': 'Li Auto Inc.',
    
    # European Companies
    'SAP': 'SAP SE',
    'ASML': 'ASML Holding N.V.',
    'SHEL': 'Shell plc',
    'BP': 'BP p.l.c.',
    'TTE': 'TotalEnergies SE',
    
    # ETFs (Popular)
    'SPY': 'SPDR S&P 500 ETF',
    'QQQ': 'Invesco QQQ Trust',
    'VTI': 'Vanguard Total Stock Market ETF',
    'IWM': 'iShares Russell 2000 ETF',
    'VWO': 'Vanguard FTSE Emerging Markets ETF',
    'ARKK': 'ARK Innovation ETF',
}

def fetch_stock_data(symbol, start_date, end_date):
    """
    Fetch stock data from Yahoo Finance
    
    Parameters:
    symbol (str): Stock symbol
    start_date (datetime): Start date for data
    end_date (datetime): End date for data
    
    Returns:
    pandas.DataFrame: Stock data with OHLCV
    """
    try:
        # Validate inputs
        if not symbol or not isinstance(symbol, str):
            print(f"Invalid symbol: {symbol}")
            return None
            
        if not start_date or not end_date:
            print("Missing start_date or end_date")
            return None
        
        # Create ticker object
        ticker = yf.Ticker(symbol)
        
        # Fetch historical data
        df = ticker.history(start=start_date, end=end_date)
        
        if df.empty:
            print(f"No data found for symbol: {symbol}")
            return None
        
        # Check if we have enough data (at least 10 rows for basic analysis)
        if len(df) < 10:
            print(f"Insufficient data for {symbol}: only {len(df)} rows")
            return None
        
        # Reset index to make Date a column
        df = df.reset_index()
        
        # Ensure Date is timezone-naive
        if df['Date'].dt.tz is not None:
            df['Date'] = df['Date'].dt.tz_localize(None)
        
        # Add symbol column for multi-stock comparison
        df['Symbol'] = symbol
        
        return df
    
    except Exception as e:
        print(f"Error fetching data for {symbol}: {str(e)}")
        return None

def fetch_multiple_stocks(symbols, start_date, end_date):
    """
    Fetch data for multiple stocks
    
    Parameters:
    symbols (list): List of stock symbols
    start_date (datetime): Start date
    end_date (datetime): End date
    
    Returns:
    dict: Dictionary of DataFrames for each symbol
    """
    stock_data = {}
    for symbol in symbols:
        df = fetch_stock_data(symbol, start_date, end_date)
        if df is not None:
            stock_data[symbol] = df
    return stock_data

def get_stock_info(symbol):
    """
    Get additional information about a stock
    
    Parameters:
    symbol (str): Stock symbol
    
    Returns:
    dict: Stock information
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # Extract relevant information
        stock_info = {
            'name': info.get('longName', symbol),
            'sector': info.get('sector', 'N/A'),
            'industry': info.get('industry', 'N/A'),
            'market_cap': info.get('marketCap', 0),
            'pe_ratio': info.get('trailingPE', 0),
            'dividend_yield': info.get('dividendYield', 0),
            '52w_high': info.get('fiftyTwoWeekHigh', 0),
            '52w_low': info.get('fiftyTwoWeekLow', 0)
        }
        return stock_info
    except:
        return None