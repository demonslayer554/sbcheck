# 🎖️ StudyBuddyBot

A production-grade Telegram bot that transforms exam preparation into a gamified experience with military-style ranks, streaks, challenges, and leaderboards.

## 🎯 Overview

StudyBuddyBot helps students build discipline and consistency through:
- **Military Rank System**: Progress from Recruit 🎯 to General 👑
- **Streak Tracking**: Build unbreakable study habits
- **Leaderboards**: Compete monthly and lifetime
- **Focus Sessions**: Timed Pomodoro-style study tracking
- **Challenges**: Join community challenges
- **Automatic Demotions**: 10 days inactive = rank demotion

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- MongoDB Atlas account (or local MongoDB)
- Telegram Bot Token (from @BotFather)

### Installation

1. **Clone the repository**
```bash
cd studyb
```

2. **Create virtual environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
- Copy `.env.example` to `.env`
- Update with your credentials:
  - `BOT_TOKEN`: Your Telegram bot token
  - `MONGO_URI`: MongoDB connection string
  - `ADMIN_ID`: Your Telegram user ID

5. **Run the bot**
```bash
python bot.py
```

## 📊 MongoDB Schema

### Collections

#### `users`
```javascript
{
  "user_id": 12345,
  "username": "student123",
  "joined_at": ISODate("2025-01-01T00:00:00Z"),
  "timezone": "Asia/Kolkata",
  "streak": 15,
  "last_active_date": "2025-01-15",
  "total_lifetime_hours": 245.5,
  "monthly_hours": {
    "2025-01": 120.5
  },
  "rank": {
    "title": "Captain",
    "symbol": "🧭",
    "band_index": 5
  },
  "squad_id": null,
  "badges": [],
  "xp": 2455,
  "opted_campaign_id": null
}
```

#### `daily_logs`
```javascript
{
  "user_id": 12345,
  "date": "2025-01-15",
  "hours": 7.5,
  "focus_sessions": 3,
  "notes": "",
  "logged_at": ISODate("2025-01-15T10:30:00Z")
}
```

#### `rank_history`
```javascript
{
  "user_id": 12345,
  "date": ISODate("2025-01-15T00:00:00Z"),
  "old_rank": "Lieutenant",
  "new_rank": "Captain",
  "reason": "progression"
}
```

### Indexes
- `users`: `{ user_id: 1 }` (unique)
- `daily_logs`: `{ user_id: 1, date: 1 }` (unique)
- `rank_history`: `{ user_id: 1, date: 1 }`

## 🎖️ Rank System

| Rank | Symbol | Band | Hours Required |
|------|--------|------|----------------|
| Recruit | 🎯 | ⚪ | 0 - 50 |
| Private | 🪖 | 🟢 | 51 - 100 |
| Corporal | ⚔️ | 🔵 | 101 - 200 |
| Sergeant | 🛡️ | 🟣 | 201 - 300 |
| Lieutenant | 🎖️ | 🟡 | 301 - 500 |
| Captain | 🧭 | 🟠 | 501 - 800 |
| Major | 🪙 | 🔴 | 801 - 1200 |
| Colonel | 🦅 | ⚜️ | 1201 - 2000 |
| General | 👑 | 💎 | 2000+ |

### Rank Progression
- Automatic promotion when hour thresholds are reached
- Progress bars show advancement within current rank
- XP system: 10 XP per hour studied

### Rank Demotion
- **Trigger**: 10 consecutive days of inactivity
- **Action**: Demote by one rank (minimum: Recruit)
- **Notification**: Automatic alert sent to user

## 📱 User Commands

### Study Tracking
- `/start` - Register and begin your journey
- `/log <hours>` - Log study hours (e.g., `/log 2.5`)
- `/startfocus <minutes>` - Start focus timer (default: 25 min)
- `/endfocus` - End focus session and log hours

### Stats & Progress
- `/profile` - View your complete stats
- `/myhistory [days]` - Show recent study logs (default: 7 days)
- `/leaderboard monthly` - Current month rankings
- `/leaderboard lifetime` - All-time rankings

### Challenges
- `/challenge` - View active challenges
- `/join_challenge <id>` - Join a challenge

### Account
- `/help` - Show all commands
- `/delete_account` - Delete all your data

## 🔧 Admin Commands

### Campaign Management
- `/admin_new_campaign <name> <start_date>` - Create campaign
- `/admin_campaigns` - List all campaigns

### Challenge Management
- `/admin_new_challenge <title> <start> <end> <hours>` - Create challenge
- `/admin_challenges` - List all challenges

### User Management
- `/admin_adjust_rank <user_id> <rank_index>` - Manually adjust rank
- `/admin_user_stats <user_id>` - View user details

### System
- `/admin_stats` - View bot statistics
- `/admin_broadcast <message>` - Broadcast to all users
- `/admin` - Show admin menu

## ⏰ Automated Jobs

### Daily Job (00:00 UTC)
- Check for inactive users (10+ days)
- Demote ranks if necessary
- Send reminder notifications (7 days inactive)

### Monthly Reset (1st of month, 00:00 UTC)
- Archive previous month's leaderboard
- Send congratulations to top 3 performers
- Reset monthly statistics

## 🏆 Leaderboards

### Monthly Leaderboard
- Resets on the 1st of each month
- Ranks users by hours studied in current month
- Top 10 displayed
- Computed via MongoDB aggregation

### Lifetime Leaderboard
- Never resets
- Ranks users by total lifetime hours
- Top 10 displayed
- Sorted by `total_lifetime_hours`

## 📈 Features

### Streak System
- Increments daily when hours are logged
- Resets if a day is missed
- Displayed in profile and after logging

### Focus Sessions
- Pomodoro-style timed sessions
- Automatically logs hours when ended
- Tracks number of focus sessions per day

### XP System
- Earn 10 XP per hour studied
- Displayed in profile
- Future: Unlock badges and achievements

### Progress Bars
Visual representation of rank progress:
```
Progress: ▰▰▰▱▱ 345 / 500 hrs
```

## 🔒 Security

- Environment variables for sensitive data
- Admin commands restricted by user ID
- Input validation on all commands
- MongoDB indexes for performance

## 📝 Example Usage

### New User Journey
```
User: /start
Bot: 🎖️ Welcome to StudyBuddyBot, Recruit!
     Your journey begins now, soldier. Make it count! 💪

User: /log 3
Bot: 🪖 Report Received!
     ✅ 3 hours logged today.
     🎯 Rank: Recruit (⚪)
     Progress: ▰▱▱▱▱ 3 / 50 hrs
     🔥 Streak: 1 days
```

### Focus Session
```
User: /startfocus 25
Bot: ⏱️ Focus Session Started!
     Duration: 25 minutes
     Stay focused, eliminate distractions!

[25 minutes later]

User: /endfocus
Bot: ✅ Focus Session Complete!
     ⏱️ Duration: 25 minutes (0.42 hrs)
     📚 Hours logged successfully!
```

### Rank Promotion
```
User: /log 5
Bot: 🎉 PROMOTION UNLOCKED!
     You're now a 🪖 Private!
     You've studied 52 hrs in total.
     Stay sharp, Private! 🎖️
```

## 🛠️ Development

### Project Structure
```
studyb/
├── bot.py                 # Main bot application
├── config.py              # Configuration and constants
├── database.py            # MongoDB operations
├── rank_system.py         # Rank logic and calculations
├── utils.py               # Utility functions
├── scheduler.py           # Automated jobs
├── handlers/
│   ├── __init__.py
│   ├── user_commands.py   # User command handlers
│   ├── leaderboard.py     # Leaderboard handlers
│   ├── challenges.py      # Challenge handlers
│   └── admin_commands.py  # Admin command handlers
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── .env.example           # Example environment file
└── README.md              # This file
```

### Adding New Features

1. **New Command**: Add handler in appropriate file under `handlers/`
2. **New Collection**: Update `database.py` with operations
3. **New Scheduled Job**: Add to `scheduler.py`
4. **New Rank Logic**: Update `rank_system.py`

### Testing

```bash
# Test database connection
python -c "import asyncio; from database import db; asyncio.run(db.connect())"

# Test bot startup
python bot.py
```

## 🚀 Deployment

### Render / Railway
1. Create new web service
2. Connect GitHub repository
3. Set environment variables
4. Deploy

### Docker (Optional)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "bot.py"]
```

## 📊 Performance

- MongoDB indexes for fast queries
- Aggregation pipelines for leaderboards
- Async operations throughout
- Efficient state management with FSM

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Open pull request

## 📄 License

MIT License - feel free to use for your own projects!

## 🆘 Support

For issues or questions:
- Check the logs in `bot.log`
- Verify MongoDB connection
- Ensure environment variables are set correctly
- Check Telegram bot token validity

## 🎯 Roadmap

- [ ] Squad/team features
- [ ] Badge system
- [ ] Weekly AI summaries
- [ ] Custom study goals
- [ ] Export data to CSV
- [ ] Mobile app integration
- [ ] Voice message logging
- [ ] Study analytics dashboard

---

**Made with 💪 for students who want to build discipline through consistency.**

Transform your exam preparation into a game. Start your journey today! 🎖️
