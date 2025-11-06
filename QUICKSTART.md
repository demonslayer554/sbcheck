# ⚡ Quick Start Guide

Get StudyBuddyBot running in 5 minutes!

## 🚀 Installation (3 steps)

### 1. Install Dependencies
```bash
cd c:\Users\User\Desktop\studyb
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Bot
Your `.env` file is already configured with:
- ✅ Bot Token
- ✅ MongoDB URI
- ✅ Admin ID

### 3. Run Bot
```bash
python bot.py
```

That's it! 🎉

## 🧪 Test Your Bot

### Option 1: Run Test Suite
```bash
python test_bot.py
```

### Option 2: Manual Test
1. Open Telegram
2. Search for your bot
3. Send `/start`
4. Send `/log 2`
5. Send `/profile`

## 📱 Basic Commands

```
/start              → Register
/log 2.5            → Log 2.5 hours
/startfocus 25      → Start 25-min focus
/endfocus           → End focus session
/profile            → View stats
/leaderboard        → See rankings
/help               → All commands
```

## 🔧 Admin Commands

```
/admin              → Admin panel
/admin_stats        → Bot statistics
/admin_broadcast    → Message all users
```

## 📊 Initialize Database (Optional)

```bash
python init_db.py init
```

## 🐛 Troubleshooting

### Bot not responding?
```bash
# Check if bot is running
# Look for "✅ Bot started successfully!" in terminal

# Check logs
type bot.log
```

### Database error?
```bash
# Test connection
python -c "import asyncio; from database import db; asyncio.run(db.connect())"
```

### Need help?
- Check `SETUP_GUIDE.md` for detailed instructions
- Check `README.md` for full documentation
- Check `API_REFERENCE.md` for command reference

## 🎯 What's Next?

1. **Invite users** to your bot
2. **Create challenges** with `/admin_new_challenge`
3. **Monitor stats** with `/admin_stats`
4. **Deploy** to Render/Railway for 24/7 operation

## 📚 Documentation

- `README.md` - Complete documentation
- `SETUP_GUIDE.md` - Detailed setup instructions
- `API_REFERENCE.md` - All commands and APIs
- `QUICKSTART.md` - This file

## 🎖️ Ready to Go!

Your StudyBuddyBot is ready to help students build discipline through gamified study tracking!

**Start the bot and begin your journey!** 💪
