# 🏗️ StudyBuddyBot Architecture

Visual guide to the bot's architecture and data flow.

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      TELEGRAM USERS                          │
│                    (Students & Admin)                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Commands & Messages
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    TELEGRAM BOT API                          │
│                  (Webhook / Long Polling)                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Updates
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      BOT.PY (Main)                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              AIOGRAM DISPATCHER                      │   │
│  │  • Update routing                                    │   │
│  │  • State management (FSM)                           │   │
│  │  • Middleware                                        │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Route to Handlers
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    COMMAND HANDLERS                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │    User      │  │  Leaderboard │  │  Challenges  │     │
│  │   Commands   │  │   Commands   │  │   Commands   │     │
│  │              │  │              │  │              │     │
│  │ • /start     │  │ • /leaderboard│ │ • /challenge │     │
│  │ • /log       │  │              │  │ • /join      │     │
│  │ • /profile   │  │              │  │              │     │
│  │ • /focus     │  │              │  │              │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                              │
│  ┌──────────────────────────────────────────────────┐      │
│  │            Admin Commands                         │      │
│  │  • /admin_stats                                   │      │
│  │  • /admin_broadcast                               │      │
│  │  • /admin_new_challenge                           │      │
│  └──────────────────────────────────────────────────┘      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Business Logic
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Rank System  │  │    Utils     │  │  Scheduler   │     │
│  │              │  │              │  │              │     │
│  │ • Calculate  │  │ • Date/Time  │  │ • Daily Job  │     │
│  │ • Progress   │  │ • Validation │  │ • Monthly    │     │
│  │ • Promote    │  │ • Formatting │  │ • Demotions  │     │
│  │ • Demote     │  │ • XP Calc    │  │ • Reminders  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ Data Operations
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    DATABASE LAYER                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              DATABASE.PY (Motor)                     │   │
│  │  • User CRUD                                         │   │
│  │  • Daily logs                                        │   │
│  │  • Rank operations                                   │   │
│  │  • Leaderboard aggregations                          │   │
│  │  • Challenge operations                              │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ MongoDB Driver
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    MONGODB ATLAS                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │  users   │ │daily_logs│ │  ranks   │ │challenges│      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                   │
│  │campaigns │ │  squads  │ │leaderboard│                  │
│  └──────────┘ └──────────┘ └──────────┘                   │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Data Flow Examples

### Example 1: User Logs Study Hours

```
User sends: /log 2.5
     │
     ▼
Telegram API receives command
     │
     ▼
Bot.py receives update
     │
     ▼
Dispatcher routes to user_commands.py
     │
     ▼
cmd_log() handler processes:
  1. Validate user exists
  2. Parse hours (2.5)
  3. Validate hours (0.1-24)
  4. Get current date
     │
     ▼
Call database.py:
  1. log_hours(user_id, date, 2.5)
  2. Update total_lifetime_hours
  3. Update monthly_hours
  4. Update streak
     │
     ▼
Call rank_system.py:
  1. get_rank_by_hours(new_total)
  2. Check for promotion
  3. calculate_progress()
     │
     ▼
Update MongoDB:
  1. Insert/update daily_logs
  2. Update users collection
  3. Insert rank_history (if promoted)
     │
     ▼
Format response message
     │
     ▼
Send to Telegram API
     │
     ▼
User receives confirmation
```

### Example 2: Daily Demotion Job

```
Scheduler triggers at 00:00 UTC
     │
     ▼
scheduler.py daily_job()
     │
     ▼
Query database.py:
  get_inactive_users(10 days)
     │
     ▼
MongoDB aggregation:
  Find users where last_active_date < today - 10
     │
     ▼
For each inactive user:
  1. Get current rank
  2. Call rank_system.demote_rank()
  3. Update database
  4. Insert rank_history
     │
     ▼
Send notification via Telegram:
  "⚠️ You've been demoted..."
     │
     ▼
Log completion
```

### Example 3: Monthly Leaderboard

```
User sends: /leaderboard monthly
     │
     ▼
leaderboard.py handler
     │
     ▼
Get current month (2025-01)
     │
     ▼
database.py:
  get_monthly_leaderboard("2025-01", 10)
     │
     ▼
MongoDB aggregation pipeline:
  1. Match logs for 2025-01
  2. Group by user_id
  3. Sum hours
  4. Sort descending
  5. Limit 10
     │
     ▼
Enrich with user data:
  For each result, get user details
     │
     ▼
Format leaderboard message:
  🥇 @user1 (🧭 Captain) — 168 hrs
  🥈 @user2 (🎖️ Lieutenant) — 142 hrs
     │
     ▼
Send to user
```

## 🗄️ Database Schema Relationships

```
┌─────────────────────────────────────────────────────────────┐
│                          USERS                               │
│  • user_id (PK)                                              │
│  • username                                                  │
│  • rank { title, symbol, band_index }                       │
│  • total_lifetime_hours                                      │
│  • streak                                                    │
│  • monthly_hours { "2025-01": 120 }                         │
└────────────┬────────────────────────────────────────────────┘
             │
             │ 1:N
             ▼
┌─────────────────────────────────────────────────────────────┐
│                       DAILY_LOGS                             │
│  • user_id (FK)                                              │
│  • date                                                      │
│  • hours                                                     │
│  • focus_sessions                                            │
└────────────┬────────────────────────────────────────────────┘
             │
             │ 1:N
             ▼
┌─────────────────────────────────────────────────────────────┐
│                     RANK_HISTORY                             │
│  • user_id (FK)                                              │
│  • date                                                      │
│  • old_rank                                                  │
│  • new_rank                                                  │
│  • reason                                                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                       CHALLENGES                             │
│  • _id (PK)                                                  │
│  • title                                                     │
│  • start_date, end_date                                      │
│  • target_hours                                              │
│  • participants [ user_id, user_id, ... ]                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                       CAMPAIGNS                              │
│  • _id (PK)                                                  │
│  • name                                                      │
│  • start_date                                                │
│  • targets [ {day, hours, desc}, ... ]                      │
└─────────────────────────────────────────────────────────────┘
```

## 🔐 Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                           │
│                                                              │
│  Layer 1: Environment Variables                             │
│  ┌────────────────────────────────────────────────┐        │
│  │ • BOT_TOKEN in .env (not in code)              │        │
│  │ • MONGO_URI in .env (not in code)              │        │
│  │ • .env in .gitignore                            │        │
│  └────────────────────────────────────────────────┘        │
│                                                              │
│  Layer 2: Admin Authorization                               │
│  ┌────────────────────────────────────────────────┐        │
│  │ • Check user_id == ADMIN_ID                     │        │
│  │ • Reject unauthorized admin commands            │        │
│  └────────────────────────────────────────────────┘        │
│                                                              │
│  Layer 3: Input Validation                                  │
│  ┌────────────────────────────────────────────────┐        │
│  │ • Validate hours (0.1-24)                       │        │
│  │ • Validate dates (YYYY-MM-DD)                   │        │
│  │ • Sanitize user inputs                          │        │
│  └────────────────────────────────────────────────┘        │
│                                                              │
│  Layer 4: Database Security                                 │
│  ┌────────────────────────────────────────────────┐        │
│  │ • MongoDB authentication                         │        │
│  │ • IP whitelisting                                │        │
│  │ • Encrypted connections (TLS)                    │        │
│  └────────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## ⚙️ State Management (FSM)

```
┌─────────────────────────────────────────────────────────────┐
│                    FOCUS SESSION FSM                         │
│                                                              │
│  ┌──────────┐                                               │
│  │  IDLE    │  No active session                            │
│  └────┬─────┘                                               │
│       │                                                      │
│       │ /startfocus                                          │
│       ▼                                                      │
│  ┌──────────┐                                               │
│  │  ACTIVE  │  Focus session running                        │
│  │          │  • Store start_time                           │
│  │          │  • Store duration                             │
│  └────┬─────┘                                               │
│       │                                                      │
│       │ /endfocus                                            │
│       ▼                                                      │
│  ┌──────────┐                                               │
│  │  IDLE    │  Session ended                                │
│  │          │  • Calculate duration                         │
│  │          │  • Log hours                                  │
│  └──────────┘                                               │
└─────────────────────────────────────────────────────────────┘
```

## 📅 Scheduler Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    APSCHEDULER                               │
│                                                              │
│  ┌────────────────────────────────────────────────┐        │
│  │  Daily Job (00:00 UTC)                          │        │
│  │  ├─ Check inactive users (10+ days)             │        │
│  │  ├─ Demote ranks                                │        │
│  │  ├─ Send notifications                          │        │
│  │  └─ Update streaks                              │        │
│  └────────────────────────────────────────────────┘        │
│                                                              │
│  ┌────────────────────────────────────────────────┐        │
│  │  Monthly Job (1st of month, 00:00 UTC)         │        │
│  │  ├─ Archive last month leaderboard              │        │
│  │  ├─ Send congratulations to top 3               │        │
│  │  └─ Reset monthly stats                         │        │
│  └────────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## 🎯 Rank Progression Flow

```
User logs hours
     │
     ▼
Calculate new total_lifetime_hours
     │
     ▼
┌─────────────────────────────────────────────┐
│  get_rank_by_hours(total_hours)             │
│                                              │
│  For each rank in RANKS:                    │
│    if min_hours ≤ total ≤ max_hours:        │
│      return rank                            │
└─────────────────────────────────────────────┘
     │
     ▼
Compare with current rank
     │
     ├─ Same rank ──────────────────┐
     │                               │
     ├─ Higher rank (PROMOTION!) ────┤
     │   • Update user.rank          │
     │   • Insert rank_history       │
     │   • Send promotion message    │
     │                               │
     └─ Lower rank (shouldn't happen)│
                                     │
                                     ▼
                            Return to user
```

## 🏆 Leaderboard Aggregation

```
MongoDB Aggregation Pipeline:

db.daily_logs.aggregate([
  // Stage 1: Filter by month
  {
    $match: {
      date: { $regex: "^2025-01" }
    }
  },
  
  // Stage 2: Group by user
  {
    $group: {
      _id: "$user_id",
      total_hours: { $sum: "$hours" }
    }
  },
  
  // Stage 3: Sort descending
  {
    $sort: {
      total_hours: -1
    }
  },
  
  // Stage 4: Limit to top 10
  {
    $limit: 10
  }
])

Result:
[
  { _id: 12345, total_hours: 168 },
  { _id: 67890, total_hours: 142 },
  ...
]

Then enrich with user data from users collection
```

## 🔄 Async Operations Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    ASYNC/AWAIT PATTERN                       │
│                                                              │
│  User Command                                                │
│       │                                                      │
│       ▼                                                      │
│  async def cmd_log(message):                                │
│       │                                                      │
│       ├─ await db.get_user(user_id)      ← Non-blocking     │
│       │                                                      │
│       ├─ await db.log_hours(...)         ← Non-blocking     │
│       │                                                      │
│       ├─ await db.update_user(...)       ← Non-blocking     │
│       │                                                      │
│       └─ await message.answer(...)       ← Non-blocking     │
│                                                              │
│  All operations are asynchronous!                           │
│  Bot can handle multiple users simultaneously               │
└─────────────────────────────────────────────────────────────┘
```

## 📊 Performance Optimizations

```
┌─────────────────────────────────────────────────────────────┐
│                    OPTIMIZATION STRATEGIES                   │
│                                                              │
│  1. Database Indexes                                         │
│     • users.user_id (unique)                                │
│     • daily_logs.(user_id, date) (compound)                 │
│     • Fast lookups and queries                              │
│                                                              │
│  2. Aggregation Pipelines                                    │
│     • Server-side computation                                │
│     • Reduce data transfer                                   │
│     • Efficient leaderboard generation                       │
│                                                              │
│  3. Async Operations                                         │
│     • Non-blocking I/O                                       │
│     • Handle multiple users concurrently                     │
│     • Better resource utilization                            │
│                                                              │
│  4. Connection Pooling                                       │
│     • Reuse database connections                             │
│     • Reduce connection overhead                             │
│     • Motor handles automatically                            │
│                                                              │
│  5. Efficient State Management                               │
│     • FSM for focus sessions                                 │
│     • Minimal memory usage                                   │
│     • Fast state transitions                                 │
└─────────────────────────────────────────────────────────────┘
```

## 🔧 Error Handling Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ERROR HANDLING LAYERS                     │
│                                                              │
│  Layer 1: Input Validation                                   │
│  ┌────────────────────────────────────────────────┐        │
│  │ Validate before processing                      │        │
│  │ Return user-friendly error messages             │        │
│  └────────────────────────────────────────────────┘        │
│                                                              │
│  Layer 2: Try-Catch Blocks                                   │
│  ┌────────────────────────────────────────────────┐        │
│  │ try:                                            │        │
│  │   await db.operation()                          │        │
│  │ except Exception as e:                          │        │
│  │   logger.error(f"Error: {e}")                   │        │
│  │   return error_message                          │        │
│  └────────────────────────────────────────────────┘        │
│                                                              │
│  Layer 3: Logging                                            │
│  ┌────────────────────────────────────────────────┐        │
│  │ Log all errors to bot.log                       │        │
│  │ Include timestamp, level, message               │        │
│  └────────────────────────────────────────────────┘        │
│                                                              │
│  Layer 4: Graceful Degradation                               │
│  ┌────────────────────────────────────────────────┐        │
│  │ If database fails, inform user                  │        │
│  │ Don't crash the bot                             │        │
│  │ Continue serving other users                    │        │
│  └────────────────────────────────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## 🎨 Design Patterns Used

### 1. **Repository Pattern**
- `database.py` abstracts all MongoDB operations
- Handlers don't interact with MongoDB directly

### 2. **Command Pattern**
- Each command is a separate handler function
- Routed through dispatcher

### 3. **Strategy Pattern**
- Different rank calculation strategies
- Pluggable leaderboard types

### 4. **Observer Pattern**
- Scheduler observes time
- Triggers jobs at specific times

### 5. **State Pattern**
- FSM for focus sessions
- Clean state transitions

## 📈 Scalability Considerations

```
Current Architecture:
  Single bot instance
  MongoDB Atlas (scalable)
  Async operations
  
Can scale to:
  • 1,000+ users easily
  • 10,000+ with optimization
  • 100,000+ with multiple instances + load balancer

Bottlenecks:
  • Telegram API rate limits (30 msg/sec)
  • MongoDB connection pool
  • Single bot instance

Solutions:
  • Multiple bot instances
  • Message queue (Redis)
  • Caching layer
  • Database sharding
```

---

**This architecture is production-ready and can handle thousands of users!** 🚀
