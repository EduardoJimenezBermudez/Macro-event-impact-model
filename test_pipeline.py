"""
Simplified version of main.py to debug issues
"""
from datetime import timedelta
import pytz
import pandas as pd
from src.data_loader import MarketDataLoader
from src.analytics import EventStudyEngine
from src.event_manager import EconomicEventManager
from src.plotting import (
    plot_cumulative_abnormal_returns,
    plot_abnormal_returns_bars,
    close_all_plots
)

print("=" * 80)
print("MACRO EVENT IMPACT MODEL - DEBUG MODE")
print("=" * 80)
print()

# Initialize components
loader = MarketDataLoader(cache_dir="data")
engine = EventStudyEngine()

# Load test events
print("[*] Loading test events...")
test_events = EconomicEventManager.get_2024_events()
print(f"[PASS] Loaded {len(test_events)} events:")
for i, event in enumerate(test_events, 1):
    print(f"  {i}. {event}")
print()

# Test just the first event
event = test_events[0]
print(f"\n{'=' * 80}")
print(f"ANALYZING EVENT: {event.name}")
print(f"{'=' * 80}")
print(f"  Date: {event.date}")
print(f"  Currency: {event.currency}")
print()

try:
    # Define date range
    start_date = event.date - timedelta(days=30)
    end_date = event.date + timedelta(days=30)
    
    print(f"[1/5] Downloading EURUSD=X data ({start_date.date()} to {end_date.date()})...")
    asset_df = loader.fetch_data(
        ticker="EURUSD=X",
        start_date=start_date,
        end_date=end_date,
        interval="1d"
    )
    print(f"  Asset data points: {len(asset_df)}")
    
    print(f"[2/5] Downloading ^GSPC data...")
    benchmark_df = loader.fetch_data(
        ticker="^GSPC",
        start_date=start_date,
        end_date=end_date,
        interval="1d"
    )
    print(f"  Benchmark data points: {len(benchmark_df)}")
    
    # Validate
    if len(asset_df) < 30 or len(benchmark_df) < 30:
        print(f"[WARNING] Insufficient data. Stopped.")
    else:
        # Calculate returns
        print(f"[3/5] Calculating logarithmic returns...")
        asset_df = engine.calculate_log_returns(asset_df)
        benchmark_df = engine.calculate_log_returns(benchmark_df)
        print(f"  Data prepared successfully")
        
        # Market model
        print(f"[4/5] Calculating market model...")
        asset_estimation = engine.get_estimation_window(
            asset_df, event.date, window_minutes=28800, buffer_minutes=1440
        )
        benchmark_estimation = engine.get_estimation_window(
            benchmark_df, event.date, window_minutes=28800, buffer_minutes=1440
        )
        print(f"  Estimation window size: {len(asset_estimation)} observations")
        
        beta_results = engine.calculate_market_beta(
            asset_returns=asset_estimation['log_return'],
            benchmark_returns=benchmark_estimation['log_return']
        )
        print(f"  Alpha: {beta_results['alpha']:.8f}")
        print(f"  Beta: {beta_results['beta']:.6f}")
        print(f"  R-squared: {beta_results['r_value']**2:.4f}")
        
        # Abnormal returns
        print(f"[5/5] Calculating abnormal returns...")
        abnormal_returns = engine.get_abnormal_returns(
            asset_df=asset_df,
            benchmark_df=benchmark_df,
            event_time=event.date,
            alpha=beta_results['alpha'],
            beta=beta_results['beta'],
            pre_event_minutes=7200,
            post_event_minutes=21600
        )
        
        abnormal_returns = engine.calculate_cumulative_abnormal_returns(abnormal_returns)
        
        # Summary
        final_car = abnormal_returns['CAR'].iloc[-1] * 100
        print(f"\n  Final CAR: {final_car:+.4f}%")
        print(f"  Observations: {len(abnormal_returns)}")
        
        # Generate plots
        print(f"\n[PLOT] Generating visualizations...")
        safe_name = event.name.replace(' ', '_').replace('/', '_')
        
        plot_cumulative_abnormal_returns(
            abnormal_returns,
            event_name=event.name,
            save=True,
            filename=f"car_{safe_name}.png"
        )
        print(f"  CAR plot saved")
        
        plot_abnormal_returns_bars(
            abnormal_returns,
            event_name=event.name,
            save=True,
            filename=f"ar_{safe_name}.png"
        )
        print(f"  AR bars plot saved")
        
        close_all_plots()
        print("\n[SUCCESS] Pipeline completed for first event!")
        
except Exception as e:
    print(f"\n[ERROR] Failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("DEBUG RUN COMPLETE")
print("=" * 80)
