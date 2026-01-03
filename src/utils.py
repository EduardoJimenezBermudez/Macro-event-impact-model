"""
Utility functions for date and timezone conversion.
"""
from datetime import datetime, timedelta
import pytz


def to_utc(dt):
    """
    Convert a datetime object to UTC timezone.
    
    Args:
        dt: datetime object (naive or timezone-aware)
        
    Returns:
        datetime object in UTC timezone
    """
    if dt.tzinfo is None:
        # Assume naive datetime is in UTC
        return pytz.UTC.localize(dt)
    else:
        # Convert timezone-aware datetime to UTC
        return dt.astimezone(pytz.UTC)


def get_date_range(days_back=7):
    """
    Generate a date range from days_back until now, in UTC.
    
    Args:
        days_back (int): Number of days to go back from today
        
    Returns:
        tuple: (start_date, end_date) as UTC datetime objects
    """
    end_date = datetime.now(pytz.UTC)
    start_date = end_date - timedelta(days=days_back)
    return start_date, end_date


def format_date_for_filename(dt):
    """
    Format a datetime object for use in filenames.
    
    Args:
        dt: datetime object
        
    Returns:
        str: formatted date string (YYYYMMDD_HHMMSS)
    """
    return dt.strftime("%Y%m%d_%H%M%S")


def parse_date(date_str, tz=pytz.UTC):
    """
    Parse a date string and convert to timezone-aware datetime.
    
    Args:
        date_str (str): Date string in ISO format
        tz: Target timezone (default: UTC)
        
    Returns:
        datetime object in specified timezone
    """
    dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        dt = pytz.UTC.localize(dt)
    return dt.astimezone(tz)
