"""
Utility functions
"""
from datetime import datetime, timedelta, date
import pytz
from typing import Optional


def get_current_date(timezone: str = "Asia/Kolkata") -> str:
    """Get current date in YYYY-MM-DD format for a timezone"""
    tz = pytz.timezone(timezone)
    return datetime.now(tz).strftime("%Y-%m-%d")


def get_current_month() -> str:
    """Get current month in YYYY-MM format"""
    return datetime.utcnow().strftime("%Y-%m")


def parse_date(date_str: str) -> Optional[date]:
    """Parse date string to date object"""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except:
        return None


def calculate_streak(last_active_date_str: Optional[str], current_date_str: str) -> int:
    """
    Calculate streak based on last active date
    Returns current streak count
    """
    if not last_active_date_str:
        return 1  # First day
    
    last_date = parse_date(last_active_date_str)
    current_date = parse_date(current_date_str)
    
    if not last_date or not current_date:
        return 1
    
    diff = (current_date - last_date).days
    
    if diff == 0:
        # Same day, maintain streak (don't increment)
        return 0  # Signal to not change streak
    elif diff == 1:
        # Consecutive day, increment streak
        return 1  # Signal to increment
    else:
        # Streak broken, reset
        return -1  # Signal to reset to 1


def format_hours(hours: float) -> str:
    """Format hours for display"""
    if hours >= 1:
        return f"{hours:.1f} hrs"
    else:
        minutes = int(hours * 60)
        return f"{minutes} mins"


def validate_hours(hours: float) -> bool:
    """Validate hours input (0.1 to 24 hours)"""
    return 0.1 <= hours <= 24.0


def get_greeting() -> str:
    """Get time-appropriate greeting"""
    hour = datetime.utcnow().hour
    
    if 5 <= hour < 12:
        return "Good morning"
    elif 12 <= hour < 17:
        return "Good afternoon"
    elif 17 <= hour < 22:
        return "Good evening"
    else:
        return "Hello"


def format_duration(minutes: int) -> str:
    """Format duration in minutes to readable string"""
    if minutes < 60:
        return f"{minutes} minutes"
    else:
        hours = minutes // 60
        mins = minutes % 60
        if mins == 0:
            return f"{hours} hour{'s' if hours > 1 else ''}"
        return f"{hours}h {mins}m"


def calculate_xp(hours: float) -> int:
    """Calculate XP from hours (10 XP per hour)"""
    return int(hours * 10)


def escape_html(text: str) -> str:
    """Escape HTML special characters"""
    if not text:
        return ""
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
