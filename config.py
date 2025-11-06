"""
Configuration module for StudyBuddyBot
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Bot Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))

# MongoDB Configuration
MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "studybuddy_bot")

# Timezone
DEFAULT_TIMEZONE = os.getenv("DEFAULT_TIMEZONE", "Asia/Kolkata")

# OpenAI (optional)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Rank System Configuration
RANKS = [
    {"title": "Recruit", "symbol": "🎯", "band": "⚪", "min_hours": 0, "max_hours": 50},
    {"title": "Private", "symbol": "🪖", "band": "🟢", "min_hours": 51, "max_hours": 100},
    {"title": "Corporal", "symbol": "⚔️", "band": "🔵", "min_hours": 101, "max_hours": 200},
    {"title": "Sergeant", "symbol": "🛡️", "band": "🟣", "min_hours": 201, "max_hours": 300},
    {"title": "Lieutenant", "symbol": "🎖️", "band": "🟡", "min_hours": 301, "max_hours": 500},
    {"title": "Captain", "symbol": "🧭", "band": "🟠", "min_hours": 501, "max_hours": 800},
    {"title": "Major", "symbol": "🪙", "band": "🔴", "min_hours": 801, "max_hours": 1200},
    {"title": "Colonel", "symbol": "🦅", "band": "⚜️", "min_hours": 1201, "max_hours": 2000},
    {"title": "General", "symbol": "👑", "band": "💎", "min_hours": 2001, "max_hours": float('inf')},
]

# Demotion Settings
INACTIVITY_DAYS_FOR_DEMOTION = 10

# Focus Session Settings
DEFAULT_FOCUS_DURATION = 25  # minutes
