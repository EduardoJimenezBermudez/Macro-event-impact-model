"""Quick diagnostic test"""
import sys
print("Python version:", sys.version)

try:
    print("Importing modules...")
    from src.event_manager import EconomicEventManager
    print("✓ event_manager imported")
    
    from src.plotting import plot_cumulative_abnormal_returns
    print("✓ plotting imported")
    
    from src.analytics import EventStudyEngine
    print("✓ analytics imported")
    
    from src.data_loader import MarketDataLoader
    print("✓ data_loader imported")
    
    print("\nTesting event loading...")
    events = EconomicEventManager.get_2024_events()
    print(f"✓ Loaded {len(events)} events")
    for i, event in enumerate(events, 1):
        print(f"  {i}. {event.name} on {event.date}")
    
    print("\n✓ All tests passed!")
    
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()
