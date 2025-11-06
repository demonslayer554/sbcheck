# 📚 StudyBuddyBot API Reference

Complete reference for all bot commands, database operations, and internal APIs.

## 🤖 Bot Commands

### User Commands

#### `/start`
**Description:** Register as a new user and begin your study journey.

**Usage:** `/start`

**Response:**
```
🎖️ Welcome to StudyBuddyBot, Recruit!
Transform your exam preparation into a game of discipline.
```

**Database Changes:**
- Creates new user document in `users` collection
- Initializes with Recruit rank (🎯)
- Sets streak to 0

---

#### `/log <hours>`
**Description:** Log study hours for today.

**Usage:** `/log 2.5`

**Parameters:**
- `hours` (float): Hours studied (0.1 to 24.0)

**Examples:**
```
/log 2.5    → Log 2.5 hours
/log 1      → Log 1 hour
/log 0.5    → Log 30 minutes
```

**Response:**
```
🪖 Report Received!
✅ 2.5 hours logged today.
🎯 Rank: Recruit (⚪)
Progress: ▰▱▱▱▱ 2.5 / 50 hrs
🔥 Streak: 1 days
```

**Database Changes:**
- Updates/creates document in `daily_logs`
- Increments `total_lifetime_hours`
- Updates `monthly_hours`
- Updates `streak` and `last_active_date`
- May trigger rank promotion

---

#### `/startfocus <minutes>`
**Description:** Start a timed focus session.

**Usage:** `/startfocus 25`

**Parameters:**
- `minutes` (int, optional): Duration in minutes (1-180, default: 25)

**Examples:**
```
/startfocus 25    → 25-minute session
/startfocus 50    → 50-minute session
/startfocus       → Default 25 minutes
```

**Response:**
```
⏱️ Focus Session Started!
Duration: 25 minutes
Stay focused, eliminate distractions!
```

**State Changes:**
- Sets FSM state to `FocusSession.active`
- Stores start time and duration

---

#### `/endfocus`
**Description:** End active focus session and log hours.

**Usage:** `/endfocus`

**Response:**
```
✅ Focus Session Complete!
⏱️ Duration: 25 minutes (0.42 hrs)
📚 Hours logged successfully!
```

**Database Changes:**
- Same as `/log` command
- Increments `focus_sessions` count for the day
- Clears FSM state

---

#### `/profile`
**Description:** View your complete statistics and progress.

**Usage:** `/profile`

**Response:**
```
👤 Profile: @username
🎯 Rank: Recruit (⚪)
Progress: ▰▱▱▱▱ 10 / 50 hrs

📊 Statistics:
🔥 Streak: 5 days
⚡ Lifetime XP: 100
📚 Total Hours: 10.0 hrs
📅 This Month: 10.0 hrs
📖 Today: 2.0 hrs

🗓️ Joined: Jan 01, 2025
```

---

#### `/myhistory [days]`
**Description:** Show recent study logs.

**Usage:** `/myhistory 7`

**Parameters:**
- `days` (int, optional): Number of days to show (1-30, default: 7)

**Response:**
```
📊 Your Last 7 Days

📅 Jan 15: 7.5 hrs (3 sessions)
📅 Jan 14: 6.0 hrs (2 sessions)
📅 Jan 13: 8.0 hrs

📈 Average: 7.2 hrs/day
📚 Total: 50.4 hrs
```

---

#### `/leaderboard <type>`
**Description:** View leaderboard rankings.

**Usage:** `/leaderboard monthly`

**Parameters:**
- `type`: `monthly` or `lifetime`

**Examples:**
```
/leaderboard monthly    → Current month rankings
/leaderboard lifetime   → All-time rankings
/leaderboard           → Defaults to monthly
```

**Response:**
```
🏆 November Discipline Board

🥇 @user1 (🧭 Captain) — 168 hrs
🥈 @user2 (🎖️ Lieutenant) — 142 hrs
🥉 @user3 (🛡️ Sergeant) — 126 hrs
```

---

#### `/challenge`
**Description:** View active challenges.

**Usage:** `/challenge`

**Response:**
```
⚔️ Active Challenges

1. Weekend Warrior
🎯 Target: 50 hrs
👥 Participants: 25
📅 2025-01-01 to 2025-01-07
ID: abc12345
```

---

#### `/join_challenge <id>`
**Description:** Join an active challenge.

**Usage:** `/join_challenge abc12345`

**Parameters:**
- `id` (string): Challenge ID from `/challenge`

**Response:**
```
⚔️ Challenge Joined!
Weekend Warrior
🎯 Target: 50 hrs
📅 2025-01-01 to 2025-01-07
```

---

#### `/help`
**Description:** Show all available commands.

**Usage:** `/help`

---

#### `/delete_account`
**Description:** Permanently delete your account and all data.

**Usage:** `/delete_account`

**Warning:** This action cannot be undone!

**Database Changes:**
- Deletes user from `users` collection
- Deletes all logs from `daily_logs`
- Deletes all entries from `rank_history`

---

### Admin Commands

#### `/admin`
**Description:** Show admin control panel.

**Access:** Admin only (ADMIN_ID)

**Usage:** `/admin`

---

#### `/admin_stats`
**Description:** View bot statistics.

**Usage:** `/admin_stats`

**Response:**
```
📊 Bot Statistics

👥 Total Users: 150
✅ Active Users: 120
📚 Total Hours Logged: 5,430.5 hrs

Rank Distribution:
• Recruit: 45
• Private: 30
• Corporal: 25
...
```

---

#### `/admin_broadcast <message>`
**Description:** Send message to all users.

**Usage:** `/admin_broadcast Happy New Year! 🎉`

**Response:**
```
✅ Broadcast complete!
Sent: 145
Failed: 5
```

---

#### `/admin_new_campaign <name> <start_date>`
**Description:** Create a new campaign.

**Usage:** `/admin_new_campaign "30 Day Challenge" 2025-01-01`

**Response:**
```
✅ Campaign created!
Name: 30 Day Challenge
Start: 2025-01-01
ID: 507f1f77bcf86cd799439011
```

---

#### `/admin_new_challenge <title> <start> <end> <hours>`
**Description:** Create a new challenge.

**Usage:** `/admin_new_challenge "Weekend Warrior" 2025-01-01 2025-01-07 50`

**Response:**
```
✅ Challenge created!
Title: Weekend Warrior
Period: 2025-01-01 to 2025-01-07
Target: 50 hrs
ID: 507f1f77bcf86cd799439012
```

---

#### `/admin_adjust_rank <user_id> <rank_index>`
**Description:** Manually adjust user's rank.

**Usage:** `/admin_adjust_rank 12345 5`

**Parameters:**
- `user_id` (int): Telegram user ID
- `rank_index` (int): Rank index (0-8)

**Rank Indexes:**
- 0: Recruit
- 1: Private
- 2: Corporal
- 3: Sergeant
- 4: Lieutenant
- 5: Captain
- 6: Major
- 7: Colonel
- 8: General

---

#### `/admin_user_stats <user_id>`
**Description:** View detailed user statistics.

**Usage:** `/admin_user_stats 12345`

---

## 🗄️ Database API

### User Operations

#### `create_user(user_id, username, timezone)`
Create a new user.

```python
user = await db.create_user(
    user_id=12345,
    username="student123",
    timezone="Asia/Kolkata"
)
```

**Returns:** User document

---

#### `get_user(user_id)`
Get user by ID.

```python
user = await db.get_user(12345)
```

**Returns:** User document or None

---

#### `update_user(user_id, update_data)`
Update user data.

```python
await db.update_user(12345, {
    "total_lifetime_hours": 100.0,
    "streak": 10
})
```

---

#### `delete_user(user_id)`
Delete user and all associated data.

```python
await db.delete_user(12345)
```

---

### Daily Logs Operations

#### `log_hours(user_id, date_str, hours, notes)`
Log study hours.

```python
await db.log_hours(
    user_id=12345,
    date_str="2025-01-15",
    hours=5.0,
    notes="Studied calculus"
)
```

---

#### `get_daily_log(user_id, date_str)`
Get log for specific date.

```python
log = await db.get_daily_log(12345, "2025-01-15")
```

---

#### `get_user_logs(user_id, limit)`
Get recent logs.

```python
logs = await db.get_user_logs(12345, limit=30)
```

---

### Rank Operations

#### `update_rank(user_id, new_rank, reason)`
Update user rank.

```python
await db.update_rank(
    user_id=12345,
    new_rank={
        "title": "Captain",
        "symbol": "🧭",
        "band_index": 5
    },
    reason="progression"
)
```

---

### Leaderboard Operations

#### `get_monthly_leaderboard(year_month, limit)`
Get monthly leaderboard.

```python
leaderboard = await db.get_monthly_leaderboard("2025-01", limit=10)
```

**Returns:** List of leaderboard entries

---

#### `get_lifetime_leaderboard(limit)`
Get lifetime leaderboard.

```python
leaderboard = await db.get_lifetime_leaderboard(limit=10)
```

---

## 🎖️ Rank System API

### `get_rank_by_hours(total_hours)`
Get rank based on total hours.

```python
from rank_system import get_rank_by_hours

rank = get_rank_by_hours(350.0)
# Returns: {"title": "Lieutenant", "symbol": "🎖️", "band_index": 4}
```

---

### `calculate_progress(total_hours)`
Calculate progress within current rank.

```python
from rank_system import calculate_progress

progress_bar, current, target, percentage = calculate_progress(350.0)
# Returns: ("▰▰▰▱▱", 350.0, 500.0, 70.0)
```

---

### `format_rank_display(rank, total_hours)`
Format rank display string.

```python
from rank_system import format_rank_display

display = format_rank_display(rank, 350.0)
# Returns: "🎖️ Rank: Lieutenant (🟡)\nProgress: ▰▰▰▱▱ 350.0 / 500 hrs"
```

---

### `demote_rank(current_band_index)`
Demote user by one rank.

```python
from rank_system import demote_rank

new_rank = demote_rank(5)  # Captain → Lieutenant
```

---

## 🛠️ Utility Functions

### `get_current_date(timezone)`
Get current date in YYYY-MM-DD format.

```python
from utils import get_current_date

date = get_current_date("Asia/Kolkata")
# Returns: "2025-01-15"
```

---

### `calculate_streak(last_active_date, current_date)`
Calculate streak status.

```python
from utils import calculate_streak

streak_change = calculate_streak("2025-01-14", "2025-01-15")
# Returns: 1 (increment), 0 (maintain), or -1 (reset)
```

---

### `validate_hours(hours)`
Validate hours input.

```python
from utils import validate_hours

is_valid = validate_hours(5.0)  # True
is_valid = validate_hours(25.0)  # False
```

---

### `calculate_xp(hours)`
Calculate XP from hours.

```python
from utils import calculate_xp

xp = calculate_xp(5.0)  # Returns: 50
```

---

## 📅 Scheduler Jobs

### Daily Job (00:00 UTC)
Automatically runs every day at midnight.

**Actions:**
1. Check for inactive users (10+ days)
2. Demote ranks if necessary
3. Send demotion notifications
4. Send reminders to 7-day inactive users

---

### Monthly Reset Job (1st of month, 00:00 UTC)
Automatically runs on the first day of each month.

**Actions:**
1. Archive previous month's leaderboard
2. Send congratulations to top 3 users
3. Reset monthly statistics

---

## 🔌 Event Hooks

### `on_startup(bot)`
Called when bot starts.

**Actions:**
- Connect to MongoDB
- Create indexes
- Start scheduler

---

### `on_shutdown(bot)`
Called when bot stops.

**Actions:**
- Close MongoDB connection
- Stop scheduler

---

## 📊 Data Models

### User Document
```javascript
{
  "user_id": 12345,
  "username": "student123",
  "joined_at": ISODate("2025-01-01"),
  "timezone": "Asia/Kolkata",
  "streak": 15,
  "last_active_date": "2025-01-15",
  "total_lifetime_hours": 245.5,
  "monthly_hours": {"2025-01": 120.5},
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

### Daily Log Document
```javascript
{
  "user_id": 12345,
  "date": "2025-01-15",
  "hours": 7.5,
  "focus_sessions": 3,
  "notes": "Studied calculus",
  "logged_at": ISODate("2025-01-15T10:30:00Z")
}
```

### Rank History Document
```javascript
{
  "user_id": 12345,
  "date": ISODate("2025-01-15"),
  "old_rank": "Lieutenant",
  "new_rank": "Captain",
  "reason": "progression"
}
```

---

## 🔐 Security

### Admin Check
```python
from config import ADMIN_ID

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID
```

### Input Validation
All user inputs are validated:
- Hours: 0.1 to 24.0
- Duration: 1 to 180 minutes
- User IDs: Positive integers
- Dates: YYYY-MM-DD format

---

## 📈 Performance

### Database Indexes
- `users.user_id`: Unique index for fast lookups
- `daily_logs.(user_id, date)`: Compound index for log queries
- `rank_history.(user_id, date)`: Index for history queries

### Aggregation Pipelines
Leaderboards use MongoDB aggregation for efficient computation:
```python
pipeline = [
    {"$match": {"date": {"$regex": f"^{year_month}"}}},
    {"$group": {"_id": "$user_id", "total_hours": {"$sum": "$hours"}}},
    {"$sort": {"total_hours": -1}},
    {"$limit": 10}
]
```

---

## 🐛 Error Handling

All database operations include error handling:
```python
try:
    user = await db.get_user(user_id)
except Exception as e:
    logger.error(f"Error getting user: {e}")
    return None
```

---

## 📝 Logging

Logs are written to:
- `bot.log` file
- Console output

Log levels:
- INFO: Normal operations
- WARNING: Potential issues
- ERROR: Errors that need attention

---

**For more information, see README.md and SETUP_GUIDE.md**
