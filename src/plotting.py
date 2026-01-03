"""
Professional visualization module for Event Study analysis.
Creates publication-quality charts for abnormal returns and cumulative abnormal returns.
"""
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend for saving plots
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime


# Set professional style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 7)
plt.rcParams['font.size'] = 10
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10


def ensure_plots_directory():
    """
    Ensure the plots directory exists.
    
    Returns:
        Path: Path to plots directory
    """
    plots_dir = Path("plots")
    plots_dir.mkdir(exist_ok=True)
    return plots_dir


def plot_cumulative_abnormal_returns(
    abnormal_returns_df,
    event_name,
    save=True,
    filename=None,
    show_confidence=True
):
    """
    Create a professional plot of Cumulative Abnormal Returns around an event.
    
    This visualization shows:
    - CAR evolution over time relative to the event
    - Event timing (vertical line at t=0)
    - Confidence interval (shaded region)
    - Clean, publication-ready styling
    
    Args:
        abnormal_returns_df (pd.DataFrame): Output from EventStudyEngine.get_abnormal_returns()
                                             Must have columns: 'relative_time', 'CAR', 'abnormal_return'
        event_name (str): Name of the event for title
        save (bool): Whether to save the plot to file
        filename (str): Custom filename (optional, auto-generated if None)
        show_confidence (bool): Whether to show confidence interval
        
    Returns:
        tuple: (fig, ax) matplotlib figure and axes objects
    """
    # Create figure and axis
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Extract data
    time = abnormal_returns_df['relative_time'].values
    car = abnormal_returns_df['CAR'].values * 100  # Convert to percentage
    ar = abnormal_returns_df['abnormal_return'].values * 100
    
    # Plot CAR line
    ax.plot(time, car, linewidth=2.5, color='#2E86AB', label='Cumulative Abnormal Return (CAR)', zorder=3)
    
    # Add confidence interval
    if show_confidence and len(ar) > 5:
        # Calculate rolling standard deviation for confidence bands
        std_ar = np.std(ar)
        confidence_95 = 1.96 * std_ar * np.sqrt(np.arange(1, len(car) + 1))
        
        ax.fill_between(
            time,
            car - confidence_95,
            car + confidence_95,
            alpha=0.2,
            color='#2E86AB',
            label='95% Confidence Interval',
            zorder=1
        )
    
    # Add event line (t=0)
    ax.axvline(x=0, color='#E63946', linestyle='--', linewidth=2, 
               label='Event Time', zorder=2, alpha=0.8)
    
    # Add horizontal zero line
    ax.axhline(y=0, color='gray', linestyle='-', linewidth=0.8, alpha=0.5, zorder=1)
    
    # Styling
    ax.set_xlabel('Time Relative to Event (minutes)', fontsize=13, fontweight='bold')
    ax.set_ylabel('Cumulative Abnormal Return (%)', fontsize=13, fontweight='bold')
    ax.set_title(f'Event Study: {event_name}\nCumulative Abnormal Returns', 
                 fontsize=15, fontweight='bold', pad=20)
    
    # Grid
    ax.grid(True, alpha=0.3, linestyle=':', linewidth=0.8)
    
    # Legend
    ax.legend(loc='best', frameon=True, shadow=True, fancybox=True)
    
    # Add summary statistics box
    final_car = car[-1]
    mean_ar = np.mean(ar)
    max_car = np.max(car)
    min_car = np.min(car)
    
    stats_text = (
        f'Final CAR: {final_car:+.3f}%\n'
        f'Mean AR: {mean_ar:+.4f}%\n'
        f'Max CAR: {max_car:+.3f}%\n'
        f'Min CAR: {min_car:+.3f}%'
    )
    
    # Position stats box
    ax.text(
        0.02, 0.98, stats_text,
        transform=ax.transAxes,
        fontsize=10,
        verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8, edgecolor='gray')
    )
    
    # Tight layout
    plt.tight_layout()
    
    # Save if requested
    if save:
        plots_dir = ensure_plots_directory()
        if filename is None:
            # Auto-generate filename
            safe_name = event_name.replace(' ', '_').replace('/', '_').replace(':', '_')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"car_{safe_name}_{timestamp}.png"
        
        filepath = plots_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"[PLOT] Saved: {filepath}")
    
    return fig, ax


def plot_abnormal_returns_bars(
    abnormal_returns_df,
    event_name,
    save=True,
    filename=None
):
    """
    Create a bar chart of individual abnormal returns around the event.
    
    Args:
        abnormal_returns_df (pd.DataFrame): Output from EventStudyEngine.get_abnormal_returns()
        event_name (str): Name of the event for title
        save (bool): Whether to save the plot to file
        filename (str): Custom filename (optional)
        
    Returns:
        tuple: (fig, ax) matplotlib figure and axes objects
    """
    fig, ax = plt.subplots(figsize=(14, 7))
    
    # Extract data
    time = abnormal_returns_df['relative_time'].values
    ar = abnormal_returns_df['abnormal_return'].values * 100  # Convert to percentage
    
    # Color bars: positive = green, negative = red
    colors = ['#06A77D' if x >= 0 else '#E63946' for x in ar]
    
    # Create bar chart
    bars = ax.bar(time, ar, color=colors, alpha=0.7, edgecolor='black', linewidth=0.5, zorder=2)
    
    # Add event line
    ax.axvline(x=0, color='black', linestyle='--', linewidth=2.5, 
               label='Event Time', zorder=3, alpha=0.9)
    
    # Add zero line
    ax.axhline(y=0, color='gray', linestyle='-', linewidth=1, alpha=0.6, zorder=1)
    
    # Styling
    ax.set_xlabel('Time Relative to Event (minutes)', fontsize=13, fontweight='bold')
    ax.set_ylabel('Abnormal Return (%)', fontsize=13, fontweight='bold')
    ax.set_title(f'Event Study: {event_name}\nAbnormal Returns by Time Period', 
                 fontsize=15, fontweight='bold', pad=20)
    
    # Grid
    ax.grid(True, alpha=0.3, axis='y', linestyle=':', linewidth=0.8)
    
    # Legend
    ax.legend(loc='best', frameon=True, shadow=True)
    
    # Tight layout
    plt.tight_layout()
    
    # Save if requested
    if save:
        plots_dir = ensure_plots_directory()
        if filename is None:
            safe_name = event_name.replace(' ', '_').replace('/', '_').replace(':', '_')
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"ar_bars_{safe_name}_{timestamp}.png"
        
        filepath = plots_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"[PLOT] Saved: {filepath}")
    
    return fig, ax


def plot_event_comparison(
    results_dict,
    metric='final_car',
    save=True,
    filename='event_comparison.png'
):
    """
    Create a comparison chart across multiple events.
    
    Args:
        results_dict (dict): Dictionary mapping event names to result DataFrames
        metric (str): Metric to compare ('final_car', 'max_car', 'mean_ar')
        save (bool): Whether to save the plot
        filename (str): Filename for saved plot
        
    Returns:
        tuple: (fig, ax) matplotlib figure and axes objects
    """
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Extract metrics
    events = []
    values = []
    
    for event_name, df in results_dict.items():
        events.append(event_name)
        
        if metric == 'final_car':
            values.append(df['CAR'].iloc[-1] * 100)
        elif metric == 'max_car':
            values.append(df['CAR'].max() * 100)
        elif metric == 'mean_ar':
            values.append(df['abnormal_return'].mean() * 100)
    
    # Color based on sign
    colors = ['#06A77D' if v >= 0 else '#E63946' for v in values]
    
    # Create horizontal bar chart
    y_pos = np.arange(len(events))
    bars = ax.barh(y_pos, values, color=colors, alpha=0.7, edgecolor='black', linewidth=1)
    
    # Add zero line
    ax.axvline(x=0, color='gray', linestyle='-', linewidth=1.5, alpha=0.6)
    
    # Styling
    ax.set_yticks(y_pos)
    ax.set_yticklabels(events)
    ax.set_xlabel('Cumulative Abnormal Return (%)', fontsize=12, fontweight='bold')
    ax.set_title(f'Event Comparison: {metric.replace("_", " ").title()}', 
                 fontsize=14, fontweight='bold', pad=15)
    
    # Grid
    ax.grid(True, alpha=0.3, axis='x', linestyle=':', linewidth=0.8)
    
    # Add value labels
    for i, (bar, value) in enumerate(zip(bars, values)):
        ax.text(value, i, f'  {value:+.2f}%', 
                va='center', ha='left' if value >= 0 else 'right',
                fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    
    # Save
    if save:
        plots_dir = ensure_plots_directory()
        filepath = plots_dir / filename
        plt.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
        print(f"[PLOT] Saved: {filepath}")
    
    return fig, ax


def close_all_plots():
    """Close all open matplotlib figures to free memory."""
    plt.close('all')
