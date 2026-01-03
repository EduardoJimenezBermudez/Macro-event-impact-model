"""Test plotting functionality"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from src.plotting import plot_cumulative_abnormal_returns, ensure_plots_directory
import pytz

# Create simple test data
print("Creating test data...")
dates = pd.date_range(start='2024-01-01', periods=20, freq='D', tz=pytz.UTC)
abnormal_returns_data = {
    'timestamp': dates,
    'abnormal_return': np.random.randn(20) * 0.001,
    'expected_return': np.random.randn(20) * 0.001
}
df = pd.DataFrame(abnormal_returns_data)
df['CAR'] = df['abnormal_return'].cumsum()

print(f"Data shape: {df.shape}")
print(df.head())

# Ensure plot directory exists
print("\nEnsuring plots directory...")
plots_dir = ensure_plots_directory()
print(f"Plots directory: {plots_dir}")

# Try to generate a plot
print("\nGenerating test plot...")
try:
    fig, ax = plot_cumulative_abnormal_returns(
        df,
        event_name="Test Event",
        save=True,
        filename="test_plot.png"
    )
    print("✓ Plot generated successfully!")
except Exception as e:
    print(f"✗ ERROR generating plot: {e}")
    import traceback
    traceback.print_exc()

# Check if file was created
import os
test_plot_path = os.path.join("plots", "test_plot.png")
if os.path.exists(test_plot_path):
    print(f"✓ Plot file created: {test_plot_path}")
else:
    print(f"✗ Plot file NOT found: {test_plot_path}")
