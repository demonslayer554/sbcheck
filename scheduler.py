"""
Scheduler for automated jobs
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timedelta
import logging

from database import db
from rank_system import demote_rank
import config
from utils import get_current_date, get_current_month

logger = logging.getLogger(__name__)


class BotScheduler:
    def __init__(self, bot):
        self.scheduler = AsyncIOScheduler()
        self.bot = bot
    
    def start(self):
        """Start all scheduled jobs"""
        # Daily job at 00:00 UTC
        self.scheduler.add_job(
            self.daily_job,
            CronTrigger(hour=0, minute=0),
            id="daily_job",
            name="Daily maintenance job"
        )
        
        # Monthly reset on 1st at 00:00 UTC
        self.scheduler.add_job(
            self.monthly_reset_job,
            CronTrigger(day=1, hour=0, minute=0),
            id="monthly_reset",
            name="Monthly leaderboard reset"
        )
        
        # MODULE 4: Weekly mission assignment (Sundays at 00:00)
        self.scheduler.add_job(
            self.weekly_mission_assignment,
            CronTrigger(day_of_week='sun', hour=0, minute=0),
            id="weekly_missions",
            name="Weekly mission assignment"
        )
        
        # MODULE 12: Daily Hall of Fame post (23:00 UTC)
        self.scheduler.add_job(
            self.post_hall_of_fame,
            CronTrigger(hour=23, minute=0),
            id="hall_of_fame",
            name="Daily Hall of Fame post"
        )
        
        # MODULE 15: Random secret missions (3 times per week)
        self.scheduler.add_job(
            self.trigger_secret_missions,
            CronTrigger(day_of_week='mon,wed,fri', hour=9, minute=0),
            id="secret_missions",
            name="Trigger secret missions"
        )
        
        # MODULE 7: Check momentum status daily
        self.scheduler.add_job(
            self.check_momentum_status,
            CronTrigger(hour=1, minute=0),
            id="momentum_check",
            name="Check momentum status"
        )
        
        # Start scheduler
        self.scheduler.start()
        logger.info("✅ Scheduler started")
    
    def stop(self):
        """Stop scheduler"""
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")
    
    async def daily_job(self):
        """
        Daily maintenance job:
        - Check for inactive users (10+ days)
        - Demote ranks if necessary
        - Send reminder notifications
        """
        logger.info("Running daily maintenance job...")
        
        try:
            # Get inactive users
            inactive_users = await db.get_inactive_users(config.INACTIVITY_DAYS_FOR_DEMOTION)
            
            demoted_count = 0
            for user in inactive_users:
                # Check if user has been inactive for exactly 10 days
                if user.get("last_active_date"):
                    last_active = datetime.strptime(user["last_active_date"], "%Y-%m-%d").date()
                    today = datetime.utcnow().date()
                    days_inactive = (today - last_active).days
                    
                    if days_inactive >= config.INACTIVITY_DAYS_FOR_DEMOTION:
                        # Demote user
                        current_rank = user["rank"]
                        
                        # Only demote if not already at lowest rank
                        if current_rank["band_index"] > 0:
                            new_rank = demote_rank(current_rank["band_index"])
                            await db.update_rank(user["user_id"], new_rank, "inactivity_demotion")
                            
                            # Send notification
                            try:
                                demotion_msg = (
                                    f"⚠️ <b>10 Days of Inactivity</b>\n\n"
                                    f"You've been demoted from {current_rank['symbol']} {current_rank['title']} "
                                    f"to {new_rank['symbol']} {new_rank['title']}.\n\n"
                                    f"Don't lose momentum, soldier! Resume your mission today. 💪\n\n"
                                    f"Use /log to record your study hours."
                                )
                                await self.bot.send_message(user["user_id"], demotion_msg, parse_mode="HTML")
                            except Exception as e:
                                logger.error(f"Failed to send demotion message to {user['user_id']}: {e}")
                            
                            demoted_count += 1
                            logger.info(f"Demoted user {user['user_id']} from {current_rank['title']} to {new_rank['title']}")
            
            logger.info(f"Daily job complete. Demoted {demoted_count} users.")
            
        except Exception as e:
            logger.error(f"Error in daily job: {e}")
    
    async def monthly_reset_job(self):
        """
        Monthly reset job:
        - Archive last month's leaderboard
        - Reset monthly stats
        - Send monthly summary to active users
        """
        logger.info("Running monthly reset job...")
        
        try:
            # Get last month
            today = datetime.utcnow()
            last_month = (today.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
            
            # Get and save last month's leaderboard
            leaderboard = await db.get_monthly_leaderboard(last_month, limit=100)
            await db.save_leaderboard_snapshot("monthly", last_month, leaderboard)
            
            logger.info(f"Archived leaderboard for {last_month}")
            
            # Send summary to top 3 users
            if len(leaderboard) >= 3:
                for entry in leaderboard[:3]:
                    try:
                        position_emoji = {1: "🥇", 2: "🥈", 3: "🥉"}[entry["rank_position"]]
                        msg = (
                            f"{position_emoji} <b>Congratulations!</b>\n\n"
                            f"You ranked <b>#{entry['rank_position']}</b> in {last_month}!\n\n"
                            f"Total hours: <b>{entry['total_hours']} hrs</b>\n"
                            f"Rank: {entry['rank']['symbol']} {entry['rank']['title']}\n\n"
                            f"Keep up the excellent work this month! 🎖️"
                        )
                        await self.bot.send_message(entry["user_id"], msg, parse_mode="HTML")
                    except Exception as e:
                        logger.error(f"Failed to send monthly summary to {entry['user_id']}: {e}")
            
            logger.info("Monthly reset complete")
            
        except Exception as e:
            logger.error(f"Error in monthly reset job: {e}")
    
    async def send_reminder_to_inactive(self):
        """Send reminder to users inactive for 7 days"""
        try:
            inactive_users = await db.get_inactive_users(7)
            
            for user in inactive_users:
                if user.get("last_active_date"):
                    last_active = datetime.strptime(user["last_active_date"], "%Y-%m-%d").date()
                    today = datetime.utcnow().date()
                    days_inactive = (today - last_active).days
                    
                    if days_inactive == 7:
                        # Send reminder
                        try:
                            reminder_msg = (
                                f"⏰ <b>Reminder: 7 Days Inactive</b>\n\n"
                                f"You haven't logged any study hours in a week.\n\n"
                                f"⚠️ 3 more days of inactivity will result in rank demotion!\n\n"
                                f"Get back on track today, soldier! 💪"
                            )
                            await self.bot.send_message(user["user_id"], reminder_msg, parse_mode="HTML")
                        except Exception as e:
                            logger.error(f"Failed to send reminder to {user['user_id']}: {e}")
            
        except Exception as e:
            logger.error(f"Error sending reminders: {e}")
    
    async def weekly_mission_assignment(self):
        """MODULE 4: Auto-assign weekly missions on Sunday"""
        logger.info("Running weekly mission assignment...")
        
        try:
            enabled = await db.get_config("module_missions_enabled", True)
            if not enabled:
                return
            
            # Get current week range
            today = datetime.utcnow()
            week_start = today - timedelta(days=today.weekday())
            week_range = week_start.strftime("%Y-W%U")
            
            # Check if mission already exists for this week
            existing = await db.get_active_mission(week_range)
            if existing:
                logger.info(f"Mission already exists for {week_range}")
                return
            
            # Auto-create a default mission (admin can customize)
            await db.create_mission(
                title="Weekly Study Challenge",
                week_range=week_range,
                target_hours=20.0,
                reward_xp=100,
                badge_emoji="🎯"
            )
            
            logger.info(f"Created weekly mission for {week_range}")
            
        except Exception as e:
            logger.error(f"Error in weekly mission assignment: {e}")
    
    async def post_hall_of_fame(self):
        """MODULE 12: Post daily Hall of Consistency to channel"""
        logger.info("Posting Hall of Fame...")
        
        try:
            enabled = await db.get_config("module_hall_enabled", True)
            if not enabled:
                return
            
            channel_id = await db.get_config("hall_of_fame_channel")
            if not channel_id:
                logger.info("Hall of Fame channel not configured")
                return
            
            # Get today's top performers
            today = get_current_date()
            hall = await db.get_hall_of_fame(today, limit=10)
            
            if not hall:
                logger.info("No data for Hall of Fame today")
                return
            
            # Get longest streak
            all_users = await db.get_all_users()
            longest_streak_user = max(all_users, key=lambda u: u.get("streak", 0))
            
            # Format message
            message = f"🏆 <b>Consistency Hall ({datetime.utcnow().strftime('%d %b')})</b>\n\n"
            
            medals = ["🥇", "🥈", "🥉"]
            for idx, entry in enumerate(hall[:3]):
                medal = medals[idx] if idx < 3 else f"{idx+1}."
                message += f"{medal} @{entry['username']} – {entry['hours']:.1f}h\n"
            
            message += f"\n🔥 <b>Longest Streak:</b> @{longest_streak_user['username']} ({longest_streak_user.get('streak', 0)} days)"
            
            # Send to channel
            await self.bot.send_message(channel_id, message, parse_mode="HTML")
            logger.info("Hall of Fame posted successfully")
            
        except Exception as e:
            logger.error(f"Error posting Hall of Fame: {e}")
    
    async def trigger_secret_missions(self):
        """MODULE 15: Randomly trigger secret missions for active users"""
        logger.info("Triggering secret missions...")
        
        try:
            enabled = await db.get_config("module_secret_missions_enabled", True)
            if not enabled:
                return
            
            # Get active users (logged in last 3 days)
            all_users = await db.get_all_users()
            cutoff = (datetime.utcnow() - timedelta(days=3)).strftime("%Y-%m-%d")
            active_users = [u for u in all_users if u.get("last_active_date", "") >= cutoff]
            
            if not active_users:
                logger.info("No active users for secret missions")
                return
            
            # Randomly select 5-10 users
            import random
            num_users = min(random.randint(5, 10), len(active_users))
            selected_users = random.sample(active_users, num_users)
            
            # Mission templates
            missions = [
                {
                    "title": "No-Distraction Ninja",
                    "description": "Study 45 min without phone check",
                    "coins": 30,
                    "badge": "🥷"
                },
                {
                    "title": "Early Bird Special",
                    "description": "Start studying before 7 AM",
                    "coins": 25,
                    "badge": "🌅"
                },
                {
                    "title": "Marathon Master",
                    "description": "Study 5 hours today",
                    "coins": 50,
                    "badge": "🏃"
                }
            ]
            
            for user in selected_users:
                mission = random.choice(missions)
                
                # Create secret mission
                await db.create_secret_mission(
                    user["user_id"],
                    mission["title"],
                    mission["description"],
                    mission["coins"],
                    mission["badge"]
                )
                
                # Send notification
                try:
                    msg = (
                        f"🎯 <b>SECRET MISSION UNLOCKED!</b>\n\n"
                        f"{mission['badge']} <b>{mission['title']}</b>\n"
                        f"{mission['description']}\n\n"
                        f"<b>Rewards:</b> {mission['coins']} coins + badge\n"
                        f"⏰ Expires in 24 hours\n\n"
                        f"Reply /missiondone when complete!"
                    )
                    await self.bot.send_message(user["user_id"], msg, parse_mode="HTML")
                except Exception as e:
                    logger.error(f"Failed to send secret mission to {user['user_id']}: {e}")
            
            logger.info(f"Triggered {num_users} secret missions")
            
        except Exception as e:
            logger.error(f"Error triggering secret missions: {e}")
    
    async def check_momentum_status(self):
        """MODULE 7: Check and update momentum status for all users"""
        logger.info("Checking momentum status...")
        
        try:
            enabled = await db.get_config("module_momentum_enabled", True)
            if not enabled:
                return
            
            from modules.momentum_system import (
                check_momentum_eligibility, activate_momentum,
                update_momentum_status, get_momentum_activation_message,
                get_momentum_expiry_message
            )
            
            all_users = await db.get_all_users()
            
            for user in all_users:
                user_id = user["user_id"]
                
                # Update existing momentum (decrement days)
                if user.get("momentum_active", False):
                    update_data = update_momentum_status(user)
                    if update_data:
                        await db.update_user(user_id, update_data)
                        
                        # Notify if expired
                        if not update_data.get("momentum_active", True):
                            try:
                                await self.bot.send_message(
                                    user_id,
                                    get_momentum_expiry_message(),
                                    parse_mode="HTML"
                                )
                            except:
                                pass
                
                # Check for new momentum activation
                else:
                    logs = await db.get_user_logs(user_id, limit=3)
                    eligible, days = check_momentum_eligibility(logs)
                    
                    if eligible:
                        update_data = activate_momentum(user)
                        await db.update_user(user_id, update_data)
                        
                        # Notify user
                        try:
                            await self.bot.send_message(
                                user_id,
                                get_momentum_activation_message(),
                                parse_mode="HTML"
                            )
                        except:
                            pass
            
            logger.info("Momentum status check complete")
            
        except Exception as e:
            logger.error(f"Error checking momentum status: {e}")


# Global scheduler instance
scheduler = None


def init_scheduler(bot):
    """Initialize scheduler with bot instance"""
    global scheduler
    scheduler = BotScheduler(bot)
    return scheduler
