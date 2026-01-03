"""Test plotting functionality with detailed debugging"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pytz
import os

print("Current working directory:", os.getcwd())

# Check if we can import plotting
try:
    from src.plotting import plot_cumulative_abnormal_returns, ensure_plots_directory
    print("✓ Plotting module imported")
except Exception as e:
    print(f"✗ Error importing plotting: {e}")
    import traceback
    traceback.print_exc()
    exit(1)

# Create simple test data
print("\nCreating test data...")
dates = pd.date_range(start='2024-01-01', periods=20, freq='D', tz=pytz.UTC)
abnormal_returns_data = {
    'timestamp': dates,
    'abnormal_return': np.random.randn(20) * 0.001,
    'expected_return': np.random.randn(20) * 0.001,
    'relative_time': np.arange(-10, 10)  # Add relative_time column
}
df = pd.DataFrame(abnormal_returns_data)
df['CAR'] = df['abnormal_return'].cumsum()

print(f"Data shape: {df.shape}")
print("Data columns:", df.columns.tolist())
print(df.head())

# Ensure plot directory exists
print("\nEnsuring plots directory...")
try:
    plots_dir = ensure_plots_directory()
    print(f"✓ Plots directory: {plots_dir}")
    print(f"  Absolute path: {plots_dir.absolute()}")
    print(f"  Exists: {plots_dir.exists()}")
except Exception as e:
    print(f"✗ Error creating plots directory: {e}")
    import traceback
    traceback.print_exc()

# Try to generate a plot
print("\nGenerating test plot...")
try:
    fig, ax = plot_cumulative_abnormal_returns(
        df,
        event_name="Test Event",
        save=True,
        filename="test_plot.png"
    )
    print("✓ plot_cumulative_abnormal_returns() completed!")
    print(f"  Figure: {fig}")
    print(f"  Axes: {ax}")
except Exception as e:
    print(f"✗ ERROR generating plot: {e}")
    import traceback
    traceback.print_exc()

# Check if file was created
print("\nChecking for plot file...")
test_plot_path = os.path.join("plots", "test_plot.png")
abs_test_plot_path = os.path.abspath(test_plot_path)
print(f"Looking for: {test_plot_path}")
print(f"Absolute path: {abs_test_plot_path}")

if os.path.exists(test_plot_path):
    file_size = os.path.getsize(test_plot_path)
    print(f"✓ Plot file created: {test_plot_path} ({file_size} bytes)")
else:
    print(f"✗ Plot file NOT found: {test_plot_path}")
    
# List all files in plots directory
print("\nListing plots directory:")
plots_path = "plots"
if os.path.exists(plots_path):
    files = os.listdir(plots_path)
    if files:
        for f in files:
            print(f"  - {f}")
    else:
        print("  (empty)")
else:
    print("  (directory does not exist)")
