# 🚀 StudyBuddyBot Setup Guide

Complete step-by-step guide to get your StudyBuddyBot up and running.

## 📋 Prerequisites

Before you begin, ensure you have:
- ✅ Python 3.11 or higher installed
- ✅ MongoDB Atlas account (free tier works)
- ✅ Telegram account
- ✅ Basic command line knowledge

## 🔧 Step 1: Create Telegram Bot

1. **Open Telegram** and search for `@BotFather`

2. **Start a chat** and send `/newbot`

3. **Follow the prompts:**
   - Choose a name: `StudyBuddyBot` (or any name)
   - Choose a username: `YourStudyBuddyBot` (must end in 'bot')

4. **Save your bot token** - looks like:
   ```
   8035221550:AAEG8810-lABoaKADB6TO042hrbia-4F0EQ
   ```

5. **Get your User ID:**
   - Search for `@userinfobot` on Telegram
   - Start chat and it will show your user ID
   - Save this number (e.g., `5127326432`)

## 🗄️ Step 2: Setup MongoDB

### Option A: MongoDB Atlas (Recommended - Free)

1. **Go to** [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas)

2. **Sign up** for free account

3. **Create a cluster:**
   - Choose FREE tier (M0)
   - Select region closest to you
   - Click "Create Cluster"

4. **Create database user:**
   - Go to "Database Access"
   - Click "Add New Database User"
   - Choose password authentication
   - Username: `snap`
   - Password: `snap1` (or your choice)
   - User Privileges: "Read and write to any database"
   - Click "Add User"

5. **Whitelist IP address:**
   - Go to "Network Access"
   - Click "Add IP Address"
   - Click "Allow Access from Anywhere" (0.0.0.0/0)
   - Click "Confirm"

6. **Get connection string:**
   - Go to "Database" → "Connect"
   - Choose "Connect your application"
   - Copy the connection string
   - Replace `<password>` with your password
   - Should look like:
     ```
     mongodb+srv://snap:snap1@cluster0.xxxxx.mongodb.net/?appName=Cluster0
     ```

### Option B: Local MongoDB

```bash
# Install MongoDB locally
# Windows: Download from mongodb.com
# Mac: brew install mongodb-community
# Linux: sudo apt-get install mongodb

# Connection string will be:
mongodb://localhost:27017
```

## 💻 Step 3: Install Python Dependencies

1. **Open terminal/command prompt**

2. **Navigate to project folder:**
   ```bash
   cd c:\Users\User\Desktop\studyb
   ```

3. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

4. **Activate virtual environment:**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Mac/Linux
   source venv/bin/activate
   ```

5. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Step 4: Configure Environment

1. **Open `.env` file** in text editor

2. **Update with your values:**
   ```env
   BOT_TOKEN=YOUR_BOT_TOKEN_HERE
   MONGO_URI=YOUR_MONGODB_CONNECTION_STRING
   MONGO_DB_NAME=studybuddy_bot
   ADMIN_ID=YOUR_TELEGRAM_USER_ID
   DEFAULT_TIMEZONE=Asia/Kolkata
   ```

3. **Example filled `.env`:**
   ```env
   BOT_TOKEN=8035221550:AAEG8810-lABoaKADB6TO042hrbia-4F0EQ
   MONGO_URI=mongodb+srv://snap:snap1@cluster0.8cla5uw.mongodb.net/?appName=Cluster0
   MONGO_DB_NAME=studybuddy_bot
   ADMIN_ID=5127326432
   DEFAULT_TIMEZONE=Asia/Kolkata
   ```

## 🚀 Step 5: Run the Bot

1. **Start the bot:**
   ```bash
   python bot.py
   ```

2. **You should see:**
   ```
   🚀 Starting StudyBuddyBot...
   ✅ Connected to MongoDB successfully
   ✅ Database indexes created
   ✅ Scheduler started
   ✅ Bot started successfully!
   🔄 Starting polling...
   ```

3. **Test the bot:**
   - Open Telegram
   - Search for your bot username
   - Send `/start`
   - You should get welcome message!

## ✅ Step 6: Verify Everything Works

### Test Basic Commands
```
/start          → Should register you
/log 2          → Should log 2 hours
/profile        → Should show your stats
/leaderboard    → Should show leaderboard
```

### Test Admin Commands
```
/admin          → Should show admin menu (only for admin)
/admin_stats    → Should show bot statistics
```

### Test Focus Session
```
/startfocus 1   → Start 1-minute focus session
[wait 1 minute]
/endfocus       → Should log the session
```

## 🐛 Troubleshooting

### Bot doesn't respond
- ✅ Check bot token is correct
- ✅ Verify bot is running (check terminal)
- ✅ Check for errors in `bot.log`

### Database connection fails
- ✅ Verify MongoDB URI is correct
- ✅ Check username/password
- ✅ Ensure IP is whitelisted in MongoDB Atlas
- ✅ Test connection: `python -c "import asyncio; from database import db; asyncio.run(db.connect())"`

### Commands not working
- ✅ Check you used `/start` first
- ✅ Verify command syntax (use `/help`)
- ✅ Check logs for errors

### Admin commands not working
- ✅ Verify ADMIN_ID matches your Telegram user ID
- ✅ Check `.env` file is loaded correctly

## 🌐 Step 7: Deploy to Production (Optional)

### Deploy to Render

1. **Create account** at [render.com](https://render.com)

2. **Create new Web Service:**
   - Connect GitHub repository
   - Choose "Python" environment
   - Build command: `pip install -r requirements.txt`
   - Start command: `python bot.py`

3. **Add environment variables:**
   - Add all variables from `.env`
   - Click "Create Web Service"

4. **Bot will be online 24/7!**

### Deploy to Railway

1. **Create account** at [railway.app](https://railway.app)

2. **New Project** → Deploy from GitHub

3. **Add environment variables** from `.env`

4. **Deploy!**

## 📊 Step 8: Monitor Your Bot

### Check Logs
```bash
# View live logs
tail -f bot.log

# View last 50 lines
tail -n 50 bot.log
```

### MongoDB Monitoring
- Login to MongoDB Atlas
- Go to "Metrics" tab
- Monitor connections, operations, storage

### Bot Statistics
```
/admin_stats    → View user count, total hours, rank distribution
```

## 🎯 Next Steps

1. **Invite users** to your bot
2. **Create challenges** with `/admin_new_challenge`
3. **Monitor leaderboards** daily
4. **Customize** ranks in `config.py` if needed
5. **Add features** from roadmap

## 📚 Additional Resources

- [Telegram Bot API Docs](https://core.telegram.org/bots/api)
- [MongoDB Documentation](https://docs.mongodb.com/)
- [aiogram Documentation](https://docs.aiogram.dev/)
- [Python asyncio Guide](https://docs.python.org/3/library/asyncio.html)

## 🆘 Getting Help

If you encounter issues:

1. **Check logs:** `bot.log` file
2. **Verify configuration:** `.env` file
3. **Test database:** Run connection test
4. **Check bot status:** Ensure it's running
5. **Review error messages:** Read carefully

## 🎉 Success!

Your StudyBuddyBot is now live! 🎖️

Users can:
- ✅ Register with `/start`
- ✅ Log study hours
- ✅ Track streaks
- ✅ Climb ranks
- ✅ Compete on leaderboards
- ✅ Join challenges

**Transform exam preparation into a game of discipline!** 💪

---

Need help? Check `README.md` for detailed documentation.
