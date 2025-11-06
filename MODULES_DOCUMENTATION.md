# StudyBuddyBot Extended Modules Documentation

## Overview
This document describes all 15 extended modules added to StudyBuddyBot. All modules are **100% backward-compatible** and can be toggled on/off independently.

---

## Module 1: Rank Efficiency Score (RES)

### Description
Calculates a composite efficiency metric based on study hours, consistency, and challenge performance.

### Formula
```
RES = (total_lifetime_hours × consistency_rate) + (challenge_points × 0.5)
```

### Commands
- `/res` - Display your current RES with breakdown

### User Fields Added
- `rank_efficiency_score` (float)
- `consistency_rate` (float)

### Example Output
```
🎯 Rank Efficiency Score
RES: ▰▰▰▰▱ 82%
Score: 245.5

📊 Breakdown:
• Consistency Rate: 92.0%
• Challenge XP: +40

Keep studying consistently to boost your RES!
```

---

## Module 2: Discipline Shield

### Description
Protects users from their first demotion after maintaining a 30-day streak.

### Mechanics
- Auto-granted at 30-day streak
- Consumes on first demotion attempt
- Regenerates after next 30-day streak
- Logged in rank_history as "shield_used" event

### Commands
- `/shield` - View shield status

### User Fields Added
- `shield_active` (boolean)
- `shield_last_used` (datetime)

### Integration
Shield check is integrated into the existing demotion logic in scheduler.

---

## Module 3: Study Ritual Tracker

### Description
Tracks the type of study session (Concept, Practice, Revision, Test) and provides weekly analytics.

### Study Types
1. **Concept** 💡 - Learning new topics
2. **Practice** 🧮 - Solving problems
3. **Revision** 📘 - Reviewing material
4. **Test** 📝 - Mock tests/exams

### Commands
- `/studytype` - View 7-day distribution

### Daily Log Fields Added
- `study_type` (string: "1", "2", "3", or "4")

### Integration
When user runs `/startfocus`, they're prompted to select study type.

---

## Module 4: Weekly Missions

### Description
Admin-created weekly challenges with target hours and XP rewards.

### Commands
**User Commands:**
- `/mission` - View active mission and progress

**Admin Commands:**
- `/createmission <title> <hours> <xp> <emoji>` - Create mission

### Database Collection
**missions:**
```json
{
  "title": "Study Marathon",
  "week_range": "2024-W45",
  "target_hours": 40.0,
  "reward_xp": 100,
  "badge_emoji": "🏆",
  "participants": {
    "user_id": hours_completed
  }
}
```

### Scheduler
Auto-creates default mission every Sunday at 00:00 UTC.

---

## Module 5: 1v1 Study Duels

### Description
Users challenge each other to simultaneous study sessions. Winner is who completes first.

### Commands
- `/duel @username <minutes>` - Challenge user
- `/myduels` - View recent duels

### Database Collection
**duels:**
```json
{
  "challenger_id": 123,
  "opponent_id": 456,
  "duration_minutes": 180,
  "status": "pending|active|completed|declined",
  "participants": [123, 456],
  "winner_id": 123
}
```

### User Fields Added
- `duels_won` (int)

---

## Module 6: Rest Days & Zero-Hour Rescue

### Description
**a) Rest Days:** Allow 2 rest days per month that don't break streak.  
**b) Zero-Hour Rescue:** Mission to save streak after missing a day.

### Commands
- `/restday` - Mark today as rest day (max 2/month)

### Database Collection
**rest_days:**
```json
{
  "user_id": 123,
  "date": "2024-11-06",
  "logged_at": "2024-11-06T12:00:00Z"
}
```

### User Fields Added
- `extra_rest_passes` (int) - Purchasable from shop

### Integration
Rest days are excluded from inactivity checks in scheduler.

---

## Module 7: Momentum Multiplier

### Description
If user exceeds daily target (3h) for 3 consecutive days, activate 1.5x XP for next 3 days.

### Commands
Automatic - no user commands. Status shown in `/profile`.

### User Fields Added
- `momentum_active` (boolean)
- `momentum_days_remaining` (int)
- `momentum_activated_at` (datetime)

### Scheduler
Daily check at 01:00 UTC to activate/update momentum.

---

## Module 8: Discipline Coins Economy

### Description
Earn 1 coin per study hour. Spend in shop for boosts and perks.

### Commands
- `/shop` - View available items
- `/buy <item_id>` - Purchase item

### Shop Items
| Item | Cost | Effect |
|------|------|--------|
| Custom Badge | 50 coins | Special badge |
| Streak Booster | 30 coins | +3 days to streak |
| Rest Pass | 20 coins | Extra rest day |
| XP Boost | 40 coins | 2x XP for 24h |
| Shield Regen | 60 coins | Instant shield |

### User Fields Added
- `discipline_coins` (int)
- `xp_boost_active` (boolean)
- `xp_boost_expires` (datetime)

---

## Module 9: Badges & Certificates

### Description
Auto-issue badges for milestones. Generate text certificates for top performers.

### Badge Categories

**Consistency:**
- 🏅 Consistency Rookie (7-day streak)
- ⚔️ Consistency Warrior (30-day streak)
- 👑 Consistency Legend (100-day streak)

**Study Hours:**
- 🎯 Century Scholar (100 hours)
- 💎 Millennium Master (1000 hours)

**Time-based:**
- 🌅 Early Bird (7 days before 6 AM)
- 🦉 Night Owl (7 days after 10 PM)
- ⚡ Weekend Warrior (Every weekend for a month)

**Competitive:**
- 🏆 Challenge Champion (5 challenges won)
- ⚔️ Duel Master (10 duels won)

### Commands
- `/badges` - View your badges
- `/availablebadges` - See all badges

### User Fields
`badges` array already exists, extended with new badge types.

---

## Module 10: Insights Dashboard

### Description
MongoDB aggregation-based analytics showing best/worst days, consistency rate, and RES.

### Commands
- `/insights` - View monthly insights

### Example Output
```
📈 Personal Insights – November 2024

📊 This Month:
• Total Hours: 45.5h
• Days Logged: 12
• Daily Average: 3.8h

📅 Best Day: Wednesday (7.8h avg)
⚠️ Weakest Day: Sunday (3.1h avg)

🔥 Consistency Rate: 91%
🎯 RES: 83
```

---

## Module 11: Focus Boosters / Power Cards

### Description
Random reward cards with special effects (e.g., 2x XP before 6 AM).

### Card Types
- 🌅 **Early Bird Card** - 2x XP before 6 AM
- 🎯 **No Break Card** - Bonus XP for 3h focus
- 🦉 **Night Owl Card** - 2x XP after 10 PM
- ⚔️ **Weekend Warrior Card** - 2x XP on weekends

### Admin Commands
- `/grantcard <user_id> <card_type>` - Grant power card

### Database Collection
**power_cards:**
```json
{
  "user_id": 123,
  "card_name": "Early Bird Card",
  "card_data": {
    "multiplier": 2.0,
    "condition": "before_6am"
  },
  "status": "active|used"
}
```

---

## Module 12: Public Hall of Consistency

### Description
Daily automated post to configured Telegram channel showing top performers.

### Admin Commands
- `/sethallchannel <channel_id>` - Configure channel

### Scheduler
Posts daily at 23:00 UTC.

### Example Post
```
🏆 Consistency Hall (6 Nov)
🥇 @NehaPrep – 9h
🥈 @RaviFocus – 8h
🥉 @AditiStudy – 7h

🔥 Longest Streak: @Ananya (112 days)
```

---

## Module 13: Momentum Analytics & Graphs

### Description
Emoji-based 30-day timeline visualization.

### Commands
- `/graph` - View 30-day momentum graph

### Example Output
```
📊 30-Day Momentum Graph

🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥
💀💀🔥🔥🔥🔥🔥✨✨⭐
⭐💫💀🔥🔥🔥🔥🔥🔥🔥

Legend:
🔥 5+ hours | ✨ 3-5h | ⭐ 1-3h | 💫 <1h | 💀 Missed

Current Streak: 7 days
```

---

## Module 14: Admin Command Room Dashboard

### Description
Admin statistics and module management interface.

### Admin Commands
- `/adminstats` - View dashboard stats
- `/modulestatus` - View all module states
- `/togglemodule <module> <on|off>` - Toggle module

### Example Output
```
📊 Admin Dashboard

👥 Users:
• Total: 150
• Active (7d): 89

⏱️ Study Hours:
• All-time: 5,234.5h
• This month: 1,234.5h
• Avg/day: 41.2h

🎖️ Rank Distribution:
• Recruit: 45
• Private: 32
• Corporal: 28
```

---

## Module 15: Secret Missions

### Description
Random micro-missions triggered 3x per week for active users.

### Commands
- `/missiondone` - Complete active secret mission

### Admin Commands
- `/triggersecret <user_id> <mission_type>` - Manually trigger

### Mission Types
- 🥷 **No-Distraction Ninja** - Study 45 min without phone (30 coins)
- 🌅 **Early Bird Special** - Start before 7 AM (25 coins)
- 🏃 **Marathon Master** - Study 5h in one day (50 coins)
- 💯 **Perfect Week** - Maintain 7-day streak (40 coins)

### Database Collection
**secret_missions:**
```json
{
  "user_id": 123,
  "title": "No-Distraction Ninja",
  "description": "Study 45 min without phone check",
  "reward_coins": 30,
  "reward_badge": "🥷",
  "status": "active|completed",
  "expires_at": "2024-11-07T12:00:00Z"
}
```

### Scheduler
Triggers Mon/Wed/Fri at 09:00 UTC for 5-10 random active users.

---

## Configuration System

All modules can be toggled via `bot_config` collection:

```python
# Enable/disable module
await db.set_config("module_res_enabled", True)
await db.set_config("module_shield_enabled", False)
```

### Available Config Keys
- `module_res_enabled`
- `module_shield_enabled`
- `module_ritual_enabled`
- `module_missions_enabled`
- `module_duels_enabled`
- `module_restday_enabled`
- `module_momentum_enabled`
- `module_coins_enabled`
- `module_badges_enabled`
- `module_insights_enabled`
- `module_powercards_enabled`
- `module_hall_enabled`
- `module_graph_enabled`
- `module_secret_missions_enabled`
- `hall_of_fame_channel` (int)

---

## Migration & Setup

### 1. Run Migration Script
```bash
python migrate_modules.py
```

This will:
- Add new fields to existing users
- Initialize bot_config
- Create database indexes

### 2. Configure Modules
```bash
# All modules enabled by default
# To disable a module:
/togglemodule <module_name> off
```

### 3. Configure Hall of Fame (Optional)
```bash
/sethallchannel -1001234567890
```

---

## Backward Compatibility

✅ **Guaranteed:**
- All existing commands work unchanged
- Existing user data preserved
- Existing rank logic untouched
- No breaking schema changes

✅ **Safe Additions:**
- New fields have defaults
- New collections are independent
- Modules check enable status
- Graceful degradation if disabled

---

## Testing

Run comprehensive tests:
```bash
python test_modules.py
```

Tests cover:
- RES calculation
- Shield mechanics
- Momentum activation
- Badge eligibility
- Coins economy
- Mission progress
- Duel lifecycle

---

## Performance Considerations

- **Aggregations:** Insights use MongoDB aggregation pipelines (efficient)
- **Scheduler:** Jobs run at off-peak hours
- **Indexes:** All new collections have proper indexes
- **Caching:** Config values cached per request

---

## Support & Troubleshooting

### Common Issues

**Module not working:**
```bash
/modulestatus  # Check if enabled
/togglemodule <module> on
```

**Hall of Fame not posting:**
```bash
/sethallchannel <channel_id>
# Ensure bot is admin in channel
```

**Badges not auto-granting:**
- Check module_badges_enabled
- Badges check on each /log command
- Manual trigger: badges are checked in daily job

---

## Future Enhancements

Potential additions (not implemented):
- Web dashboard (React)
- Certificate PNG generation (PIL)
- Advanced analytics charts
- Team competitions
- Study streaks leaderboard

---

## Credits

Extended modules designed for StudyBuddyBot v2.0  
All modules are deterministic and AI-free (< 5% AI usage for optional summaries)

---

**Last Updated:** November 2024  
**Version:** 2.0.0
