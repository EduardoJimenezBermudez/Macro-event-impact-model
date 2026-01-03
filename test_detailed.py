"""Test with detailed output capture"""
import sys
import os

# Capture everything
class Logger:
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "w", encoding='utf-8')

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)
        self.log.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()

sys.stdout = Logger("detailed_output.txt")
sys.stderr = sys.stdout

# Now run the pipeline
print("Starting detailed pipeline test...")
print(f"Working directory: {os.getcwd()}")
print()

from datetime import timedelta
import pytz
from src.data_loader import MarketDataLoader
from src.analytics import EventStudyEngine
from src.event_manager import EconomicEventManager
from src.plotting import plot_cumulative_abnormal_returns, plot_abnormal_returns_bars

# Initialize
loader = MarketDataLoader(cache_dir="data")
engine = EventStudyEngine()

# Load events
events = EconomicEventManager.get_2024_events()
print(f"Loaded {len(events)} events\n")

# Process first event
event = events[0]
print(f"Processing: {event.name}")
print(f"Date: {event.date}")

try:
    start_date = event.date - timedelta(days=30)
    end_date = event.date + timedelta(days=30)
    
    print("\nFetching data...")
    asset_df = loader.fetch_data("EURUSD=X", start_date, end_date, "1d")
    benchmark_df = loader.fetch_data("^GSPC", start_date, end_date, "1d")
    print(f"Asset: {len(asset_df)} rows, Benchmark: {len(benchmark_df)} rows")
    
    if len(asset_df) < 30 or len(benchmark_df) < 30:
        print("INSUFFICIENT DATA - SKIPPING")
    else:
        print("\nCalculating returns...")
        asset_df = engine.calculate_log_returns(asset_df)
        benchmark_df = engine.calculate_log_returns(benchmark_df)
        
        print("Calculating market model...")
        asset_est = engine.get_estimation_window(asset_df, event.date, 28800, 1440)
        bench_est = engine.get_estimation_window(benchmark_df, event.date, 28800, 1440)
        
        beta_results = engine.calculate_market_beta(
            asset_est['log_return'], bench_est['log_return']
        )
        print(f"Alpha: {beta_results['alpha']:.6f}, Beta: {beta_results['beta']:.6f}")
        
        print("\nCalculating abnormal returns...")
        abnormal_returns = engine.get_abnormal_returns(
            asset_df, benchmark_df, event.date,
            beta_results['alpha'], beta_results['beta'],
            7200, 21600
        )
        abnormal_returns = engine.calculate_cumulative_abnormal_returns(abnormal_returns)
        
        final_car = abnormal_returns['CAR'].iloc[-1] * 100
        print(f"Final CAR: {final_car:+.4f}%")
        print(f"Abnormal returns shape: {abnormal_returns.shape}")
        print(f"Columns: {abnormal_returns.columns.tolist()}")
        
        print("\n*** GENERATING PLOTS ***")
        safe_name = event.name.replace(' ', '_').replace('/', '_')
        
        print(f"Calling plot_cumulative_abnormal_returns...")
        fig1, ax1 = plot_cumulative_abnormal_returns(
            abnormal_returns,
            event_name=event.name,
            save=True,
            filename=f"car_{safe_name}.png"
        )
        print(f"  Returned: fig={fig1}, ax={ax1}")
        
        print(f"Calling plot_abnormal_returns_bars...")
        fig2, ax2 = plot_abnormal_returns_bars(
            abnormal_returns,
            event_name=event.name,
            save=True,
            filename=f"ar_{safe_name}.png"
        )
        print(f"  Returned: fig={fig2}, ax={ax2}")
        
        print("\n*** CHECKING FILES ***")
        import os
        plots_dir = "plots"
        if os.path.exists(plots_dir):
            files = os.listdir(plots_dir)
            print(f"Files in plots/: {files}")
            for f in files:
                full_path = os.path.join(plots_dir, f)
                size = os.path.getsize(full_path)
                print(f"  {f}: {size} bytes")
        else:
            print("plots/ directory does not exist!")
        
        print("\nSUCCESS!")
        
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()

print("\nTest complete.")
sys.stdout.log.close()
