"""
Event Study Analytics Engine for Macro Event Impact Model.
Implements robust financial mathematics for abnormal returns calculation.
"""
import pandas as pd
import numpy as np
from scipy.stats import linregress
import pytz
from datetime import timedelta


class EventStudyEngine:
    """
    Event Study Engine implementing the standard methodology for
    analyzing abnormal returns around macro events.
    
    Methodology:
    1. Estimation Window: Pre-event period to calibrate the market model
    2. Event Window: Period around the event to measure abnormal returns
    3. Market Model: AR = R_asset - (α + β * R_market)
    """
    
    def __init__(self):
        """Initialize the Event Study Engine."""
        pass
    
    def calculate_log_returns(self, df):
        """
        Calculate logarithmic returns for financial precision.
        
        Log returns have superior mathematical properties:
        - Additive across time (compound returns)
        - Symmetric for gains/losses
        - Better for statistical analysis (closer to normal distribution)
        
        Args:
            df (pd.DataFrame): DataFrame with 'Close' price column
            
        Returns:
            pd.DataFrame: Original DataFrame with 'log_return' column added
        """
        df = df.copy()
        
        # Calculate log returns: ln(P_t / P_{t-1})
        df['log_return'] = np.log(df['Close'] / df['Close'].shift(1))
        
        # First row will be NaN, which is expected
        return df
    
    def get_estimation_window(self, df, event_time, window_minutes=60, buffer_minutes=10):
        """
        Extract the estimation window for calibrating the market model.
        
        The estimation window is used to calculate alpha and beta BEFORE the event,
        ensuring the model is not contaminated by the event itself.
        
        Standard practice:
        - Window ends BEFORE the event (buffer to avoid contamination)
        - Sufficient length for statistical significance (typically 60+ observations)
        
        Args:
            df (pd.DataFrame): DataFrame with datetime index and returns
            event_time (datetime): Event timestamp (UTC)
            window_minutes (int): Length of estimation window in minutes
            buffer_minutes (int): Buffer period before event (default: 10 min)
            
        Returns:
            pd.DataFrame: Subset of data in estimation window [t-70, t-10]
            
        Raises:
            ValueError: If insufficient data in estimation window
        """
        # Ensure event_time is timezone-aware UTC
        if event_time.tzinfo is None:
            event_time = pytz.UTC.localize(event_time)
        else:
            event_time = event_time.astimezone(pytz.UTC)
        
        # Define window bounds
        estimation_end = event_time - timedelta(minutes=buffer_minutes)
        estimation_start = estimation_end - timedelta(minutes=window_minutes)
        
        # Extract data in estimation window
        estimation_data = df[(df.index >= estimation_start) & (df.index < estimation_end)].copy()
        
        # Remove any NaN values
        estimation_data = estimation_data.dropna()
        
        # Validate sufficient data (adjusted for daily data)
        if len(estimation_data) < 10:
            raise ValueError(
                f"Insufficient data in estimation window. "
                f"Found {len(estimation_data)} observations, need at least 10. "
                f"Window: {estimation_start} to {estimation_end}"
            )
        
        return estimation_data
    
    def calculate_market_beta(self, asset_returns, benchmark_returns):
        """
        Calculate market model parameters (α, β) using OLS regression.
        
        Market Model: R_asset = α + β * R_benchmark + ε
        
        Where:
        - α (alpha): Asset's excess return independent of market
        - β (beta): Asset's sensitivity to market movements
        - β > 1: More volatile than market
        - β < 1: Less volatile than market
        - β < 0: Inverse relationship with market
        
        Args:
            asset_returns (pd.Series or array): Asset returns
            benchmark_returns (pd.Series or array): Benchmark (market) returns
            
        Returns:
            dict: {
                'alpha': float,
                'beta': float,
                'r_value': float (correlation),
                'p_value': float (statistical significance),
                'std_err': float (standard error of beta)
            }
            
        Raises:
            ValueError: If insufficient data or arrays don't align
        """
        # Convert to numpy arrays and remove NaN
        asset_arr = np.array(asset_returns)
        benchmark_arr = np.array(benchmark_returns)
        
        # Create mask for valid observations (both non-NaN)
        valid_mask = ~(np.isnan(asset_arr) | np.isnan(benchmark_arr))
        
        asset_clean = asset_arr[valid_mask]
        benchmark_clean = benchmark_arr[valid_mask]
        
        # Validate sufficient data
        if len(asset_clean) < 10:
            raise ValueError(
                f"Insufficient valid observations for regression. "
                f"Found {len(asset_clean)}, need at least 10."
            )
        
        # Perform OLS regression
        slope, intercept, r_value, p_value, std_err = linregress(benchmark_clean, asset_clean)
        
        return {
            'alpha': intercept,
            'beta': slope,
            'r_value': r_value,
            'p_value': p_value,
            'std_err': std_err,
            'n_observations': len(asset_clean)
        }
    
    def get_abnormal_returns(self, asset_df, benchmark_df, event_time, alpha, beta,
                            pre_event_minutes=5, post_event_minutes=30):
        """
        Calculate abnormal returns in the event window using the market model.
        
        Abnormal Return (AR): The portion of return NOT explained by market movements.
        AR_t = R_asset,t - (α + β * R_benchmark,t)
        
        Positive AR indicates the asset outperformed its expected return based on market.
        Negative AR indicates underperformance.
        
        Args:
            asset_df (pd.DataFrame): Asset data with 'log_return' column
            benchmark_df (pd.DataFrame): Benchmark data with 'log_return' column
            event_time (datetime): Event timestamp (UTC)
            alpha (float): Intercept from market model
            beta (float): Beta from market model
            pre_event_minutes (int): Minutes before event to include (default: 5)
            post_event_minutes (int): Minutes after event to include (default: 30)
            
        Returns:
            pd.DataFrame: DataFrame with columns:
                - 'relative_time': Minutes relative to event (t=0)
                - 'timestamp': Absolute timestamp
                - 'asset_return': Actual asset return
                - 'expected_return': Expected return from market model
                - 'abnormal_return': AR = actual - expected
                - 'benchmark_return': Market return for reference
        """
        # Ensure event_time is timezone-aware UTC
        if event_time.tzinfo is None:
            event_time = pytz.UTC.localize(event_time)
        else:
            event_time = event_time.astimezone(pytz.UTC)
        
        # Define event window bounds
        window_start = event_time - timedelta(minutes=pre_event_minutes)
        window_end = event_time + timedelta(minutes=post_event_minutes)
        
        # Extract event window data
        asset_window = asset_df[(asset_df.index >= window_start) & 
                                (asset_df.index <= window_end)].copy()
        benchmark_window = benchmark_df[(benchmark_df.index >= window_start) & 
                                        (benchmark_df.index <= window_end)].copy()
        
        # Align the two DataFrames on timestamp
        combined = pd.DataFrame({
            'asset_return': asset_window['log_return'],
            'benchmark_return': benchmark_window['log_return']
        })
        
        # Remove rows where either return is NaN
        combined = combined.dropna()
        
        if len(combined) == 0:
            raise ValueError(
                f"No valid data in event window [{window_start}, {window_end}]. "
                f"Check that both asset and benchmark have data for this period."
            )
        
        # Calculate expected return using market model: E[R] = α + β * R_market
        combined['expected_return'] = alpha + beta * combined['benchmark_return']
        
        # Calculate abnormal return: AR = R_actual - E[R]
        combined['abnormal_return'] = combined['asset_return'] - combined['expected_return']
        
        # Calculate relative time in minutes from event
        combined['relative_time'] = (combined.index - event_time).total_seconds() / 60.0
        
        # Add absolute timestamp for reference
        combined['timestamp'] = combined.index
        
        # Reset index and reorder columns for clarity
        result = combined.reset_index(drop=True)
        result = result[['relative_time', 'timestamp', 'asset_return', 
                        'benchmark_return', 'expected_return', 'abnormal_return']]
        
        return result
    
    def calculate_cumulative_abnormal_returns(self, abnormal_returns_df):
        """
        Calculate Cumulative Abnormal Returns (CAR) over the event window.
        
        CAR measures the total abnormal impact of an event over time.
        
        Args:
            abnormal_returns_df (pd.DataFrame): Output from get_abnormal_returns()
            
        Returns:
            pd.DataFrame: Original DataFrame with 'CAR' column added
        """
        df = abnormal_returns_df.copy()
        df['CAR'] = df['abnormal_return'].cumsum()
        return df
