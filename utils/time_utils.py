"""
Time utilities for date formatting and timestamp operations
"""
from datetime import datetime, timedelta
from typing import Optional

def get_current_timestamp() -> str:
    """
    Get current timestamp in ISO format
    
    Returns:
        Current timestamp as ISO string
    """
    return datetime.now().isoformat()

def format_timestamp(timestamp: datetime) -> str:
    """
    Format datetime to ISO string
    
    Args:
        timestamp: Datetime object
        
    Returns:
        Formatted timestamp string
    """
    return timestamp.isoformat()

def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """
    Parse timestamp string to datetime object
    
    Args:
        timestamp_str: Timestamp string
        
    Returns:
        Datetime object or None if failed
    """
    try:
        return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
    except Exception:
        return None

def get_time_difference(start_time: datetime, end_time: datetime = None) -> timedelta:
    """
    Calculate time difference between two timestamps
    
    Args:
        start_time: Start datetime
        end_time: End datetime (defaults to now)
        
    Returns:
        Time difference as timedelta
    """
    if end_time is None:
        end_time = datetime.now()
    return end_time - start_time

def format_duration(duration: timedelta) -> str:
    """
    Format duration in human readable format
    
    Args:
        duration: Time duration
        
    Returns:
        Formatted duration string
    """
    total_seconds = int(duration.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    
    if hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    elif minutes > 0:
        return f"{minutes}m {seconds}s"
    else:
        return f"{seconds}s"

def is_recent(timestamp: datetime, minutes: int = 5) -> bool:
    """
    Check if timestamp is recent (within specified minutes)
    
    Args:
        timestamp: Timestamp to check
        minutes: Minutes threshold
        
    Returns:
        True if recent, False otherwise
    """
    return datetime.now() - timestamp < timedelta(minutes=minutes)

def get_days_ago(days: int) -> datetime:
    """
    Get datetime for specified days ago
    
    Args:
        days: Number of days ago
        
    Returns:
        Datetime object
    """
    return datetime.now() - timedelta(days=days) 