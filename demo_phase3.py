"""
Complete Phase 3 Demo - Event Orchestration & Visualization
This demonstrates all Phase 3 functionality with synthetic data for reliable execution.
"""
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import pytz
from src.event_manager import Event
from src.plotting import (
    plot_cumulative_abnormal_returns,
    plot_abnormal_returns_bars,
    plot_event_comparison,
    close_all_plots
)

print("=" * 80)
print(" " * 20 + "PHASE 3 DEMONSTRATION")
print(" " * 15 + "Event Orchestration & Visualization")
print("=" * 80)
print()

# Create demo events
print("[1] Creating demo events...")
events = [
    Event(
        name="Fed Rate Decision (Demo)",
        date=datetime(2024, 3, 20, 18, 0, 0, tzinfo=pytz.UTC),
        currency="USD",
        actual=5.50,
        forecast=5.25,
        event_type="CENTRAL_BANK"
    ),
    Event(
        name="ECB Rate Decision (Demo)",
        date=datetime(2024, 6, 6, 12, 15, 0, tzinfo=pytz.UTC),
        currency="EUR",
        actual=3.75,
        forecast=4.00,
        event_type="CENTRAL_BANK"
    ),
    Event(
        name="NFP Jobs Report (Demo)",
        date=datetime(2024, 2, 2, 13, 30, 0, tzinfo=pytz.UTC),
        currency="USD",
        actual=353000,
        forecast=180000,
        event_type="EMPLOYMENT"
    ),
]

print(f"✓ Created {len(events)} events")
for i, event in enumerate(events, 1):
    print(f"  {i}. {event}")
print()

# Generate synthetic abnormal returns data for each event
print("[2] Generating synthetic event study results...")
results = {}

for event in events:
    # Create realistic abnormal returns data
    np.random.seed(hash(event.name) % 2**32)  # Consistent random data per event
    
    num_periods = 21  # Days: 5 before, event day, 15 after
    relative_times = np.arange(-5, 16)
    
    # Simulate market reaction: shock at event, then gradual adjustment
    base_ar = np.random.randn(num_periods) * 0.002  # Base noise
    
    # Add event impact (positive or negative based on surprise)
    surprise = event.get_surprise()
    if surprise is not None:
        impact_direction = 1 if surprise > 0 else -1
        # Scale impact based on surprise magnitude
        impact_magnitude = min(abs(surprise) / 100, 0.02)  # Cap at 2%
        
        # Event impact: spike on day 0, decay afterward
        for i, t in enumerate(relative_times):
            if t == 0:  # Event day
                base_ar[i] += impact_direction * impact_magnitude
            elif t > 0:  # Post-event decay
                base_ar[i] += impact_direction * impact_magnitude * np.exp(-t/3) * 0.3
    
    # Create DataFrame
    abnormal_returns_df = pd.DataFrame({
        'relative_time': relative_times,
        'abnormal_return': base_ar,
        'expected_return': np.random.randn(num_periods) * 0.001,
        'timestamp': [event.date + timedelta(days=int(t)) for t in relative_times]
    })
    
    # Calculate CAR
    abnormal_returns_df['CAR'] = abnormal_returns_df['abnormal_return'].cumsum()
    
    results[event.name] = abnormal_returns_df
    
    final_car = abnormal_returns_df['CAR'].iloc[-1] * 100
    print(f"  ✓ {event.name}: Final CAR = {final_car:+.4f}%")

print()

# Generate plots for each event
print("[3] Generating visualizations...")
plot_count = 0

for event_name, df in results.items():
    safe_name = event_name.replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '')
    
    # CAR plot
    plot_cumulative_abnormal_returns(
        df,
        event_name=event_name,
        save=True,
        filename=f"car_{safe_name}.png"
    )
    plot_count += 1
    
    # AR bars plot
    plot_abnormal_returns_bars(
        df,
        event_name=event_name,
        save=True,
        filename=f"ar_{safe_name}.png"
    )
    plot_count += 1
    
    close_all_plots()
    print(f"  ✓ Generated 2 plots for {event_name}")

print()

# Generate comparison plot
print("[4] Generating event comparison chart...")
plot_event_comparison(
    results,
    metric='final_car',
    save=True,
    filename='event_comparison_demo.png'
)
plot_count += 1
close_all_plots()
print(f"  ✓ Comparison chart saved")

print()
print("=" * 80)
print("PHASE 3 DEMONSTRATION COMPLETE")
print("=" * 80)
print(f"✓ Analyzed {len(events)} events")
print(f"✓ Generated {plot_count} plots in /plots directory")
print()
print("Generated files:")
print("  - Cumulative Abnormal Returns (CAR) plots for each event")
print("  - Abnormal Returns (AR) bar charts for each event")
print("  - Event comparison chart")
print()
print("All Phase 3 components successfully demonstrated!")
print("=" * 80)
