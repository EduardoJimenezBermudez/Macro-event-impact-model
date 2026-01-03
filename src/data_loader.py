"""
MarketDataLoader - Robust data ingestion class for financial market data.
Handles data fetching, caching, and timezone normalization.
"""
import os
import pandas as pd
import yfinance as yf
import pytz
from datetime import datetime
from pathlib import Path


class MarketDataLoader:
    """
    A robust market data loader using yfinance with built-in caching.
    All data is automatically converted to UTC to avoid DST issues.
    """
    
    def __init__(self, cache_dir="data"):
        """
        Initialize the MarketDataLoader.
        
        Args:
            cache_dir (str): Directory to store cached data files
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
    def _get_cache_filename(self, ticker, start_date, end_date, interval):
        """
        Generate a standardized cache filename.
        
        Args:
            ticker (str): Trading symbol
            start_date (datetime): Start date
            end_date (datetime): End date
            interval (str): Data interval
            
        Returns:
            Path: Cache file path
        """
        start_str = start_date.strftime("%Y%m%d_%H%M%S")
        end_str = end_date.strftime("%Y%m%d_%H%M%S")
        ticker_clean = ticker.replace("=", "_").replace("^", "_")
        filename = f"{ticker_clean}_{start_str}_{end_str}_{interval}.csv"
        return self.cache_dir / filename
    
    def _load_from_cache(self, cache_path):
        """
        Load data from cache if available.
        
        Args:
            cache_path (Path): Path to cache file
            
        Returns:
            pd.DataFrame or None: Cached data or None if not found
        """
        if cache_path.exists():
            print(f"[CACHE] Loading data from cache: {cache_path.name}")
            df = pd.read_csv(cache_path, index_col=0, parse_dates=True)
            # Ensure timezone is UTC
            if df.index.tz is None:
                df.index = df.index.tz_localize(pytz.UTC)
            else:
                df.index = df.index.tz_convert(pytz.UTC)
            return df
        return None
    
    def _save_to_cache(self, df, cache_path):
        """
        Save data to cache.
        
        Args:
            df (pd.DataFrame): Data to cache
            cache_path (Path): Path to cache file
        """
        df.to_csv(cache_path)
        print(f"[CACHE] Data saved to cache: {cache_path.name}")
    
    def fetch_data(self, ticker, start_date, end_date, interval="1m"):
        """
        Fetch market data for a given ticker and time range.
        
        This method will:
        1. Check if data exists in cache
        2. If not, download from yfinance
        3. Convert all timestamps to UTC
        4. Save to cache for future use
        
        Args:
            ticker (str): Trading symbol (e.g., "EURUSD=X", "AAPL")
            start_date (str or datetime): Start date
            end_date (str or datetime): End date
            interval (str): Data interval - valid values:
                           1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo
        
        Returns:
            pd.DataFrame: Market data with UTC timestamps
            
        Raises:
            ValueError: If ticker is invalid or data fetch fails
            Exception: For other API errors
        """
        # Convert dates to datetime if needed
        if isinstance(start_date, str):
            start_date = pd.to_datetime(start_date)
        if isinstance(end_date, str):
            end_date = pd.to_datetime(end_date)
            
        # Ensure dates are timezone-aware (UTC)
        if start_date.tzinfo is None:
            start_date = pytz.UTC.localize(start_date)
        else:
            start_date = start_date.astimezone(pytz.UTC)
            
        if end_date.tzinfo is None:
            end_date = pytz.UTC.localize(end_date)
        else:
            end_date = end_date.astimezone(pytz.UTC)
        
        # Check cache first
        cache_path = self._get_cache_filename(ticker, start_date, end_date, interval)
        cached_data = self._load_from_cache(cache_path)
        if cached_data is not None:
            return cached_data
        
        # Fetch from yfinance
        print(f"[DOWNLOAD] Downloading {ticker} data from {start_date.date()} to {end_date.date()} (interval: {interval})...")
        
        try:
            # Download data
            ticker_obj = yf.Ticker(ticker)
            df = ticker_obj.history(
                start=start_date,
                end=end_date,
                interval=interval,
                auto_adjust=True,
                actions=False
            )
            
            # Validate data
            if df.empty:
                raise ValueError(
                    f"No data returned for ticker '{ticker}'. "
                    f"Please verify the ticker symbol and date range. "
                    f"Note: 1-minute data is only available for the last 7 days."
                )
            
            # Force conversion to UTC
            if df.index.tz is None:
                df.index = df.index.tz_localize(pytz.UTC)
            else:
                df.index = df.index.tz_convert(pytz.UTC)
            
            # Save to cache
            self._save_to_cache(df, cache_path)
            
            print(f"[PASS] Successfully downloaded {len(df)} data points")
            return df
            
        except Exception as e:
            error_msg = f"Error fetching data for ticker '{ticker}': {str(e)}"
            print(f"[ERROR] {error_msg}")
            raise ValueError(error_msg) from e
    
    def get_latest_price(self, ticker):
        """
        Get the latest available price for a ticker.
        
        Args:
            ticker (str): Trading symbol
            
        Returns:
            float: Latest close price
        """
        try:
            ticker_obj = yf.Ticker(ticker)
            data = ticker_obj.history(period="1d")
            if data.empty:
                raise ValueError(f"No data available for {ticker}")
            return data['Close'].iloc[-1]
        except Exception as e:
            raise ValueError(f"Error fetching latest price for '{ticker}': {str(e)}") from e
