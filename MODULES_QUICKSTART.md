# Extended Modules Quick Start Guide

## 🚀 Installation & Setup

### Step 1: Run Migration
```bash
python migrate_modules.py
```

This will:
- ✅ Add new fields to existing users
- ✅ Initialize bot configuration
- ✅ Create database indexes for new collections

### Step 2: Restart Bot
```bash
python bot.py
# or
.\run.bat  # Windows
```

### Step 3: Verify Installation
Send to bot:
```
/modulestatus
```

All modules should show as "Enabled" ✅

---

## 📚 Quick Command Reference

### User Commands

| Command | Module | Description |
|---------|--------|-------------|
| `/res` | 1 | View Rank Efficiency Score |
| `/shield` | 2 | Check Discipline Shield status |
| `/studytype` | 3 | View 7-day study distribution |
| `/mission` | 4 | View active weekly mission |
| `/duel @user <min>` | 5 | Challenge to study duel |
| `/myduels` | 5 | View recent duels |
| `/restday` | 6 | Mark today as rest day (2/month) |
| `/shop` | 8 | View Discipline Coins shop |
| `/buy <item>` | 8 | Purchase shop item |
| `/badges` | 9 | View your badges |
| `/insights` | 10 | View monthly analytics |
| `/graph` | 13 | View 30-day momentum graph |
| `/missiondone` | 15 | Complete secret mission |

### Admin Commands

| Command | Description |
|---------|-------------|
| `/togglemodule <module> <on\|off>` | Enable/disable module |
| `/modulestatus` | View all module states |
| `/createmission <title> <hrs> <xp> <emoji>` | Create weekly mission |
| `/grantcard <user_id> <type>` | Grant power card |
| `/triggersecret <user_id> <type>` | Trigger secret mission |
| `/sethallchannel <channel_id>` | Set Hall of Fame channel |
| `/adminstats` | View admin dashboard |

---

## 🎯 Common Use Cases

### For Users

#### 1. Check Your Efficiency
```
/res
```
See your Rank Efficiency Score and consistency rate.

#### 2. Track Study Types
```
/studytype
```
View breakdown of Concept vs Practice vs Revision vs Test sessions.

#### 3. Earn Coins
Study 1 hour = 1 coin automatically.
```
/shop
/buy streak_boost
```

#### 4. Challenge a Friend
```
/duel @friend 180
```
3-hour study duel!

#### 5. View Your Progress
```
/graph
```
See 30-day emoji timeline.

### For Admins

#### 1. Create Weekly Mission
```
/createmission "November Marathon" 40 150 🏆
```

#### 2. Configure Hall of Fame
```
/sethallchannel -1001234567890
```

#### 3. Disable a Module
```
/togglemodule duels off
```

#### 4. Grant Rewards
```
/grantcard 123456789 early_bird
/triggersecret 123456789 marathon
```

#### 5. View Statistics
```
/adminstats
```

---

## 🔧 Configuration

### Module Toggle
All modules are **enabled by default**. To disable:

```
/togglemodule res off
/togglemodule shield off
/togglemodule ritual off
/togglemodule missions off
/togglemodule duels off
/togglemodule restday off
/togglemodule momentum off
/togglemodule coins off
/togglemodule badges off
/togglemodule insights off
/togglemodule powercards off
/togglemodule hall off
/togglemodule graph off
/togglemodule secret_missions off
```

### Hall of Fame Setup
1. Create a Telegram channel
2. Add bot as admin
3. Get channel ID (forward message to @userinfobot)
4. Set channel:
```
/sethallchannel -1001234567890
```

Daily posts will appear at 23:00 UTC.

---

## 🧪 Testing

Run comprehensive tests:
```bash
python test_modules.py
```

Expected output:
```
🧪 Running Extended Modules Tests...

📋 TestModule1_RES
  ✅ test_calculate_res_basic
  ✅ test_calculate_res_zero
  ...

📊 Test Results: 45/45 passed
🎉 All tests passed!
```

---

## 📊 Scheduler Jobs

New automated jobs:

| Job | Schedule | Description |
|-----|----------|-------------|
| Weekly Missions | Sun 00:00 UTC | Auto-create mission |
| Hall of Fame | Daily 23:00 UTC | Post to channel |
| Secret Missions | Mon/Wed/Fri 09:00 UTC | Trigger for 5-10 users |
| Momentum Check | Daily 01:00 UTC | Update momentum status |

---

## 🐛 Troubleshooting

### Module Not Working

**Check if enabled:**
```
/modulestatus
```

**Enable it:**
```
/togglemodule <module> on
```

### Hall of Fame Not Posting

1. Check channel configured:
```
/adminstats
```

2. Verify bot is admin in channel

3. Check module enabled:
```
/togglemodule hall on
```

### Badges Not Auto-Granting

Badges check on:
- Every `/log` command
- Daily maintenance job

Manual check: Wait for next daily job (00:00 UTC)

### Coins Not Increasing

Coins earned automatically on `/log`:
- 1 coin per study hour
- Check balance: `/shop`

### Migration Issues

If migration fails:
```bash
# Check MongoDB connection
python -c "from database import db; import asyncio; asyncio.run(db.connect())"

# Re-run migration
python migrate_modules.py
```

---

## 📈 Best Practices

### For Users

1. **Log study type** every session for better insights
2. **Use rest days wisely** (only 2 per month)
3. **Save coins** for important purchases
4. **Check `/insights`** weekly to optimize study patterns
5. **Complete secret missions** for bonus rewards

### For Admins

1. **Create weekly missions** every Sunday
2. **Monitor `/adminstats`** regularly
3. **Grant power cards** as rewards for top performers
4. **Configure Hall of Fame** to motivate community
5. **Toggle modules** based on user feedback

---

## 🔄 Backward Compatibility

✅ **100% Compatible:**
- All existing commands work unchanged
- Existing user data preserved
- No breaking changes to schema
- Existing rank logic intact

✅ **Safe to Deploy:**
- New fields have defaults
- Modules check enable status
- Graceful degradation if disabled
- Can rollback by disabling modules

---

## 📞 Support

### Check Logs
```bash
tail -f bot.log
```

### Common Log Patterns

**Module disabled:**
```
Module res is disabled, skipping
```

**Scheduler running:**
```
Running weekly mission assignment...
Created weekly mission for 2024-W45
```

**Error in module:**
```
Error in momentum check: <details>
```

---

## 🎓 Learning Path

### Week 1: Core Features
- Learn `/res` and `/shield`
- Start tracking study types
- Check `/insights` weekly

### Week 2: Gamification
- Earn coins via `/shop`
- Try `/duel` with friends
- Complete first mission

### Week 3: Advanced
- Use `/graph` for patterns
- Activate momentum mode
- Unlock badges

### Week 4: Mastery
- Optimize based on insights
- Complete secret missions
- Reach Hall of Fame

---

## 🚀 Next Steps

1. ✅ Run migration
2. ✅ Restart bot
3. ✅ Test with `/res` command
4. ✅ Configure Hall of Fame (optional)
5. ✅ Create first weekly mission
6. ✅ Announce new features to users

---

## 📝 Changelog

### v2.0.0 (November 2024)
- ✨ Added 15 new modules
- 🎯 RES scoring system
- 🛡️ Discipline Shield
- 📊 Study ritual tracking
- 🎖️ Weekly missions
- ⚔️ Study duels
- 🧘 Rest days
- ⚡ Momentum multiplier
- 🪙 Coins economy
- 🏅 Badge system
- 📈 Insights dashboard
- 🃏 Power cards
- 🏆 Hall of Fame
- 📊 Momentum graphs
- 🎯 Secret missions
- 👨‍💼 Admin dashboard

---

**Ready to go!** 🎉

For detailed documentation, see `MODULES_DOCUMENTATION.md`
