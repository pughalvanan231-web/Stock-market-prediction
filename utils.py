"""
Utility functions for the Stock Trend Analysis app
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def format_large_number(num):
    """
    Format large numbers with K, M, B suffixes
    
    Parameters:
    num (float): Number to format
    
    Returns:
    str: Formatted number string
    """
    if num >= 1e9:
        return f"${num/1e9:.2f}B"
    elif num >= 1e6:
        return f"${num/1e6:.2f}M"
    elif num >= 1e3:
        return f"${num/1e3:.2f}K"
    else:
        return f"${num:.2f}"

def create_download_link(df, filename="stock_data.csv"):
    """
    Create a download link for DataFrame
    
    Parameters:
    df (pandas.DataFrame): DataFrame to download
    filename (str): Name of the file
    
    Returns:
    str: CSV content
    """
    csv = df.to_csv(index=False)
    return csv

def get_date_range_preset(preset):
    """
    Get date range based on preset
    
    Parameters:
    preset (str): Preset name (1M, 3M, 6M, 1Y, 5Y)
    
    Returns:
    tuple: Start date and end date
    """
    end_date = datetime.now()
    
    if preset == "1M":
        start_date = end_date - timedelta(days=30)
    elif preset == "3M":
        start_date = end_date - timedelta(days=90)
    elif preset == "6M":
        start_date = end_date - timedelta(days=180)
    elif preset == "1Y":
        start_date = end_date - timedelta(days=365)
    elif preset == "5Y":
        start_date = end_date - timedelta(days=1825)
    else:
        start_date = end_date - timedelta(days=365)
    
    return start_date, end_date

def calculate_portfolio_metrics(stock_data):
    """
    Calculate portfolio metrics for comparison
    
    Parameters:
    stock_data (dict): Dictionary of stock DataFrames
    
    Returns:
    dict: Portfolio metrics
    """
    metrics = {}
    
    for symbol, df in stock_data.items():
        if df is not None and not df.empty:
            returns = df['Close'].pct_change().dropna()
            metrics[symbol] = {
                'total_return': (df['Close'].iloc[-1] / df['Close'].iloc[0] - 1) * 100,
                'volatility': returns.std() * np.sqrt(252) * 100,
                'sharpe_ratio': returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0,
                'max_drawdown': (df['Close'] / df['Close'].cummax() - 1).min() * 100
            }
    
    return metrics

def validate_dates(start_date, end_date):
    """
    Validate date range
    
    Parameters:
    start_date (datetime): Start date
    end_date (datetime): End date
    
    Returns:
    dict: Validation result with 'valid' boolean and 'message' string
    """
    if start_date >= end_date:
        return {'valid': False, 'message': 'Start date must be before end date'}
    
    if end_date > datetime.now():
        return {'valid': False, 'message': 'End date cannot be in the future'}
    
    return {'valid': True, 'message': 'Dates are valid'}
