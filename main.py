"""
Macro Event Impact Model - Phase 3: Event Orchestration & Visualization
Complete pipeline for analyzing macroeconomic event impacts on markets.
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
    plot_event_comparison,
    close_all_plots
)


def analyze_single_event(event, loader, engine, asset_ticker="EURUSD=X", benchmark_ticker="^GSPC"):
    """
    Analyze a single economic event's impact on markets.
    
    Args:
        event: Event object to analyze
        loader: MarketDataLoader instance
        engine: EventStudyEngine instance
        asset_ticker (str): Asset to analyze (default: EURUSD)
        benchmark_ticker (str): Benchmark for comparison (default: S&P500)
        
    Returns:
        pd.DataFrame or None: Abnormal returns DataFrame if successful, None otherwise
    """
    print(f"\n{'=' * 80}")
    print(f"ANALYZING EVENT: {event.name}")
    print(f"{'=' * 80}")
    print(f"  Date: {event.date}")
    print(f"  Currency: {event.currency}")
    if event.actual is not None and event.forecast is not None:
        surprise = event.get_surprise()
        print(f"  Actual: {event.actual}, Forecast: {event.forecast}, Surprise: {surprise:+.2f}")
    print()
    
    try:
        # Define date range: +/- 30 days around event for daily data
        start_date = event.date - timedelta(days=30)
        end_date = event.date + timedelta(days=30)
        
        print(f"[1/5] Downloading {asset_ticker} data ({start_date.date()} to {end_date.date()})...")
        asset_df = loader.fetch_data(
            ticker=asset_ticker,
            start_date=start_date,
            end_date=end_date,
            interval="1d"  # Daily data for better historical availability
        )
        
        print(f"[2/5] Downloading {benchmark_ticker} data...")
        benchmark_df = loader.fetch_data(
            ticker=benchmark_ticker,
            start_date=start_date,
            end_date=end_date,
            interval="1d"
        )
        
        print(f"  Asset data points: {len(asset_df)}")
        print(f"  Benchmark data points: {len(benchmark_df)}")
        
        # Validate sufficient data (lower threshold for daily data)
        if len(asset_df) < 30 or len(benchmark_df) <30:
            print(f"[WARNING] Insufficient data for {event.name}. Skipping...")
            return None
        
        # Calculate log returns
        print(f"[3/5] Calculating logarithmic returns...")
        asset_df = engine.calculate_log_returns(asset_df)
        benchmark_df = engine.calculate_log_returns(benchmark_df)
        
        print(f"  Data prepared successfully")
        
        # Calculate market model parameters
        print(f"[4/5] Calculating market model (alpha, beta)...")
        
        # Use longer estimation window for daily data (20 days trading period)
        try:
            asset_estimation = engine.get_estimation_window(
                asset_df, event.date, window_minutes=28800, buffer_minutes=1440  # 20 days window, 1 day buffer
            )
            benchmark_estimation = engine.get_estimation_window(
                benchmark_df, event.date, window_minutes=28800, buffer_minutes=1440
            )
        except ValueError as e:
            print(f"[WARNING] Could not get estimation window: {e}")
            print("  Trying shorter window...")
            asset_estimation = engine.get_estimation_window(
                asset_df, event.date, window_minutes=14400, buffer_minutes=1440  # 10 days window
            )
            benchmark_estimation = engine.get_estimation_window(
                benchmark_df, event.date, window_minutes=14400, buffer_minutes=1440
            )
        
        print(f"  Estimation window size: {len(asset_estimation)} observations")
        
        beta_results = engine.calculate_market_beta(
            asset_returns=asset_estimation['log_return'],
            benchmark_returns=benchmark_estimation['log_return']
        )
        
        print(f"  Alpha: {beta_results['alpha']:.8f}")
        print(f"  Beta: {beta_results['beta']:.6f}")
        print(f"  R-squared: {beta_results['r_value']**2:.4f}")
        
        # Calculate abnormal returns
        print(f"[5/5] Calculating abnormal returns...")
        
        # Event window: 5 days before to 15 days after (in minutes for daily data)
        abnormal_returns = engine.get_abnormal_returns(
            asset_df=asset_df,
            benchmark_df=benchmark_df,
            event_time=event.date,
            alpha=beta_results['alpha'],
            beta=beta_results['beta'],
            pre_event_minutes=7200,   # 5 days before
            post_event_minutes=21600  # 15 days after
        )
        
        # Add CAR
        abnormal_returns = engine.calculate_cumulative_abnormal_returns(abnormal_returns)
        
        # Display summary
        final_car = abnormal_returns['CAR'].iloc[-1] * 100
        mean_ar = abnormal_returns['abnormal_return'].mean() * 100
        max_car = abnormal_returns['CAR'].max() * 100
        min_car = abnormal_returns['CAR'].min() * 100
        
        print()
        print("-" * 80)
        print("RESULTS SUMMARY")
        print("-" * 80)
        print(f"  Observations: {len(abnormal_returns)}")
        print(f"  Final CAR: {final_car:+.4f}%")
        print(f"  Mean AR: {mean_ar:+.5f}%")
        print(f"  Max CAR: {max_car:+.4f}%")
        print(f"  Min CAR: {min_car:+.4f}%")
        
        # Statistical significance
        std_ar = abnormal_returns['abnormal_return'].std()
        if abs(final_car / 100) > 2 * std_ar:
            print(f"  Significance: SIGNIFICANT (CAR > 2 * std_ar)")
        else:
            print(f"  Significance: Not significant")
        
        print()
        
        return abnormal_returns
        
    except Exception as e:
        print(f"[ERROR] Failed to analyze {event.name}: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """
    Main pipeline: Load events, analyze each, generate visualizations.
    """
    print()
    print("=" * 80)
    print(" " * 20 + "MACRO EVENT IMPACT MODEL")
    print(" " * 15 + "Phase 3: Event Orchestration & Visualization")
    print("=" * 80)
    print()
    
    # Initialize components
    loader = MarketDataLoader(cache_dir="data")
    engine = EventStudyEngine()
    
    # Load test events
    print("[*] Loading test events...")
    test_events = EconomicEventManager.get_2024_events()  # Use 2024 events for better data availability
    print(f"[PASS] Loaded {len(test_events)} events for analysis:")
    for i, event in enumerate(test_events, 1):
        print(f"  {i}. {event}")
    print()
    
    # Storage for results
    results = {}
    event_summaries = []
    
    # Analyze each event
    for event in test_events:
        abnormal_returns = analyze_single_event(
            event=event,
            loader=loader,
            engine=engine,
            asset_ticker="EURUSD=X",
            benchmark_ticker="^GSPC"
        )
        
        if abnormal_returns is not None:
            # Store results
            results[event.name] = abnormal_returns
            
            # Generate plots
            print(f"[PLOT] Generating visualizations for {event.name}...")
            
            # Safe filename
            safe_name = event.name.replace(' ', '_').replace('/', '_')
            
            # CAR plot
            plot_cumulative_abnormal_returns(
                abnormal_returns,
                event_name=event.name,
                save=True,
                filename=f"car_{safe_name}.png"
            )
            
            # AR bar chart
            plot_abnormal_returns_bars(
                abnormal_returns,
                event_name=event.name,
                save=True,
                filename=f"ar_{safe_name}.png"
            )
            
            close_all_plots()  # Free memory
            
            # Store summary
            final_car = abnormal_returns['CAR'].iloc[-1] * 100
            event_summaries.append({
                'Event': event.name,
                'Date': event.date.strftime('%Y-%m-%d'),
                'Final CAR (%)': f"{final_car:+.4f}",
                'Observations': len(abnormal_returns)
            })
    
    # Final Summary
    print()
    print("=" * 80)
    print("PIPELINE COMPLETE - FINAL SUMMARY")
    print("=" * 80)
    print()
    
    if event_summaries:
        summary_df = pd.DataFrame(event_summaries)
        print(summary_df.to_string(index=False))
        print()
        print(f"[SUCCESS] Analyzed {len(results)} events successfully")
        print(f"[SUCCESS] Generated {len(results) * 2} plots in /plots directory")
        
        # Comparison chart
        if len(results) > 1:
            print()
            print("[PLOT] Generating event comparison chart...")
            plot_event_comparison(
                results,
                metric='final_car',
                save=True,
                filename='event_comparison.png'
            )
            close_all_plots()
    else:
        print("[WARNING] No events were successfully analyzed")
        print("  This may be due to data availability issues with historical events")
        print("  Try using more recent events (2024) or different tickers")
    
    print()
    print("=" * 80)
    print("[SUCCESS] Event Study Pipeline Completed!")
    print("=" * 80)
    print()


if __name__ == "__main__":
    main()
