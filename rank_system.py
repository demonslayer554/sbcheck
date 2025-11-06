"""
Rank System Logic
"""
import config
from typing import Dict, Tuple


def get_rank_by_hours(total_hours: float) -> Dict:
    """
    Get rank based on total lifetime hours
    Returns rank dict with title, symbol, and band_index
    """
    for idx, rank in enumerate(config.RANKS):
        if rank["min_hours"] <= total_hours <= rank["max_hours"]:
            return {
                "title": rank["title"],
                "symbol": rank["symbol"],
                "band_index": idx
            }
    
    # Default to highest rank if beyond max
    last_rank = config.RANKS[-1]
    return {
        "title": last_rank["title"],
        "symbol": last_rank["symbol"],
        "band_index": len(config.RANKS) - 1
    }


def get_rank_info(band_index: int) -> Dict:
    """Get full rank info by band index"""
    if 0 <= band_index < len(config.RANKS):
        return config.RANKS[band_index]
    return config.RANKS[0]


def calculate_progress(total_hours: float) -> Tuple[str, float, float, float]:
    """
    Calculate progress bar and percentage for current rank
    Returns: (progress_bar, current_hours, target_hours, percentage)
    """
    rank = get_rank_by_hours(total_hours)
    rank_info = get_rank_info(rank["band_index"])
    
    min_hours = rank_info["min_hours"]
    max_hours = rank_info["max_hours"]
    
    if max_hours == float('inf'):
        # Max rank reached
        return "▰▰▰▰▰", total_hours, max_hours, 100.0
    
    current_in_band = total_hours - min_hours
    band_range = max_hours - min_hours
    percentage = (current_in_band / band_range) * 100 if band_range > 0 else 0
    
    # Create progress bar (5 segments)
    filled = int((percentage / 100) * 5)
    progress_bar = "▰" * filled + "▱" * (5 - filled)
    
    return progress_bar, total_hours, max_hours, percentage


def demote_rank(current_band_index: int) -> Dict:
    """
    Demote user by one rank
    Returns new rank dict
    """
    new_index = max(0, current_band_index - 1)
    rank_info = get_rank_info(new_index)
    
    return {
        "title": rank_info["title"],
        "symbol": rank_info["symbol"],
        "band_index": new_index
    }


def format_rank_display(rank: Dict, total_hours: float) -> str:
    """
    Format rank display with progress bar
    """
    rank_info = get_rank_info(rank["band_index"])
    progress_bar, current, target, percentage = calculate_progress(total_hours)
    
    if target == float('inf'):
        return f"{rank['symbol']} Rank: {rank['title']} ({rank_info['band']})\nProgress: {progress_bar} {current:.1f} hrs (MAX RANK)"
    
    return f"{rank['symbol']} Rank: {rank['title']} ({rank_info['band']})\nProgress: {progress_bar} {current:.1f} / {target} hrs"


def get_medal_emoji(position: int) -> str:
    """Get medal emoji for leaderboard position"""
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    return medals.get(position, f"{position}.")
