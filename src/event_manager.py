"""
Economic Event Manager - Manages macroeconomic events for analysis.
Provides structured event data for event study backtesting.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional
import pytz


@dataclass
class Event:
    """
    Represents a macroeconomic event with all relevant metadata.
    
    Attributes:
        name (str): Event name (e.g., "Fed Interest Rate Decision")
        date (datetime): Event timestamp in UTC
        currency (str): Affected currency/country code (e.g., "USD", "EUR")
        actual (Optional[float]): Actual value released (if applicable)
        forecast (Optional[float]): Market forecast/consensus (if applicable)
        event_type (str): Category (e.g., "CENTRAL_BANK", "INFLATION", "EMPLOYMENT")
    """
    name: str
    date: datetime
    currency: str
    actual: Optional[float] = None
    forecast: Optional[float] = None
    event_type: str = "OTHER"
    
    def __post_init__(self):
        """Ensure date is timezone-aware UTC."""
        if self.date.tzinfo is None:
            self.date = pytz.UTC.localize(self.date)
        else:
            self.date = self.date.astimezone(pytz.UTC)
    
    def get_surprise(self) -> Optional[float]:
        """
        Calculate the surprise magnitude (actual - forecast).
        
        Returns:
            float or None: Surprise value if both actual and forecast available
        """
        if self.actual is not None and self.forecast is not None:
            return self.actual - self.forecast
        return None
    
    def __str__(self):
        """String representation for logging."""
        surprise = self.get_surprise()
        surprise_str = f", Surprise: {surprise:+.2f}" if surprise is not None else ""
        return f"{self.name} ({self.currency}) on {self.date.strftime('%Y-%m-%d %H:%M UTC')}{surprise_str}"


class EconomicEventManager:
    """
    Manages a collection of economic events for analysis.
    
    Provides methods to load, filter, and retrieve events for backtesting.
    """
    
    def __init__(self):
        """Initialize the event manager."""
        self.events: List[Event] = []
    
    def add_event(self, event: Event):
        """
        Add an event to the manager.
        
        Args:
            event (Event): Event to add
        """
        self.events.append(event)
    
    def get_events_by_currency(self, currency: str) -> List[Event]:
        """
        Filter events by currency.
        
        Args:
            currency (str): Currency code (e.g., "USD")
            
        Returns:
            List[Event]: Events affecting the specified currency
        """
        return [e for e in self.events if e.currency == currency]
    
    def get_events_by_type(self, event_type: str) -> List[Event]:
        """
        Filter events by type.
        
        Args:
            event_type (str): Event type (e.g., "CENTRAL_BANK")
            
        Returns:
            List[Event]: Events of the specified type
        """
        return [e for e in self.events if e.event_type == event_type]
    
    @staticmethod
    def get_test_events() -> List[Event]:
        """
        Get a predefined list of major historical events for testing.
        
        These are real, high-impact macroeconomic announcements that
        historically moved markets significantly.
        
        Returns:
            List[Event]: List of 3 major historical events with precise timestamps
        """
        events = [
            # Fed Interest Rate Decision - May 2023 (75 bps hike)
            Event(
                name="FOMC Interest Rate Decision",
                date=datetime(2023, 5, 3, 18, 0, 0, tzinfo=pytz.UTC),  # 2:00 PM EST
                currency="USD",
                actual=5.25,      # Target rate raised to 5.00-5.25%
                forecast=5.00,    # Market expected 25 bps hike
                event_type="CENTRAL_BANK"
            ),
            
            # US CPI Release - July 2023 (Inflation surprise)
            Event(
                name="US Consumer Price Index (CPI)",
                date=datetime(2023, 7, 12, 12, 30, 0, tzinfo=pytz.UTC),  # 8:30 AM EST
                currency="USD",
                actual=3.0,       # YoY inflation rate
                forecast=3.1,     # Lower than expected (dovish)
                event_type="INFLATION"
            ),
            
            # ECB Interest Rate Decision - September 2023
            Event(
                name="ECB Interest Rate Decision",
                date=datetime(2023, 9, 14, 12, 15, 0, tzinfo=pytz.UTC),  # 2:15 PM CET
                currency="EUR",
                actual=4.50,      # Deposit facility rate
                forecast=4.25,    # Hawkish surprise
                event_type="CENTRAL_BANK"
            ),
        ]
        
        return events
    
    @staticmethod
    def get_2024_events() -> List[Event]:
        """
        Get major 2024 events for more recent analysis.
        
        Note: Yahoo Finance has better data availability for recent events.
        
        Returns:
            List[Event]: List of major 2024 events
        """
        events = [
            # Fed Rate Decision - March 2024
            Event(
                name="FOMC Interest Rate Decision",
                date=datetime(2024, 3, 20, 18, 0, 0, tzinfo=pytz.UTC),
                currency="USD",
                actual=5.50,
                forecast=5.50,
                event_type="CENTRAL_BANK"
            ),
            
            # US Non-Farm Payrolls - February 2024 (Strong jobs report)
            Event(
                name="US Non-Farm Payrolls",
                date=datetime(2024, 2, 2, 13, 30, 0, tzinfo=pytz.UTC),
                currency="USD",
                actual=353000,    # Jobs added (in thousands)
                forecast=180000,  # Massive beat
                event_type="EMPLOYMENT"
            ),
            
            # ECB Rate Decision - June 2024 (First cut)
            Event(
                name="ECB Interest Rate Decision",
                date=datetime(2024, 6, 6, 12, 15, 0, tzinfo=pytz.UTC),
                currency="EUR",
                actual=3.75,      # First rate cut
                forecast=4.00,
                event_type="CENTRAL_BANK"
            ),
        ]
        
        return events
    
    def load_events(self, events: List[Event]):
        """
        Load multiple events at once.
        
        Args:
            events (List[Event]): List of events to add
        """
        self.events.extend(events)
    
    def clear_events(self):
        """Clear all events from the manager."""
        self.events = []
    
    def __len__(self):
        """Return number of events."""
        return len(self.events)
    
    def __iter__(self):
        """Iterate over events."""
        return iter(self.events)
