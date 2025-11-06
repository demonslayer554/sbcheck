"""
MongoDB Database Connection and Operations
"""
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, IndexModel
from datetime import datetime, date
import config
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)


class Database:
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db = None
        
    async def connect(self):
        """Connect to MongoDB and create indexes"""
        try:
            self.client = AsyncIOMotorClient(config.MONGO_URI)
            self.db = self.client[config.MONGO_DB_NAME]
            
            # Create indexes
            await self._create_indexes()
            logger.info("✅ Connected to MongoDB successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to MongoDB: {e}")
            raise
    
    async def _create_indexes(self):
        """Create necessary indexes for collections"""
        # Users collection
        await self.db.users.create_index([("user_id", ASCENDING)], unique=True)
        
        # Daily logs collection
        await self.db.daily_logs.create_index([
            ("user_id", ASCENDING),
            ("date", ASCENDING)
        ], unique=True)
        
        # Rank history collection
        await self.db.rank_history.create_index([("user_id", ASCENDING), ("date", ASCENDING)])
        
        # Leaderboards collection
        await self.db.leaderboards.create_index([("type", ASCENDING), ("period", ASCENDING)])
        
        # New collections for modules
        await self.db.missions.create_index([("week_range", ASCENDING)])
        await self.db.duels.create_index([("participants", ASCENDING), ("created_at", ASCENDING)])
        await self.db.power_cards.create_index([("user_id", ASCENDING)])
        await self.db.bot_config.create_index([("key", ASCENDING)], unique=True)
        await self.db.rest_days.create_index([("user_id", ASCENDING), ("date", ASCENDING)])
        await self.db.secret_missions.create_index([("user_id", ASCENDING), ("status", ASCENDING)])
        
        logger.info("✅ Database indexes created")
    
    async def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
    
    # ==================== USER OPERATIONS ====================
    
    async def create_user(self, user_id: int, username: str = None, timezone: str = None) -> Dict:
        """Create a new user"""
        user_data = {
            "user_id": user_id,
            "username": username or f"user_{user_id}",
            "joined_at": datetime.utcnow(),
            "timezone": timezone or config.DEFAULT_TIMEZONE,
            "streak": 0,
            "last_active_date": None,
            "total_lifetime_hours": 0.0,
            "monthly_hours": {},
            "rank": {
                "title": "Recruit",
                "symbol": "🎯",
                "band_index": 0
            },
            "squad_id": None,
            "badges": [],
            "xp": 0,
            "opted_campaign_id": None,
            "focus_sessions": {}
        }
        
        await self.db.users.insert_one(user_data)
        return user_data
    
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user by user_id"""
        return await self.db.users.find_one({"user_id": user_id})
    
    async def update_user(self, user_id: int, update_data: Dict):
        """Update user data"""
        await self.db.users.update_one(
            {"user_id": user_id},
            {"$set": update_data}
        )
    
    async def delete_user(self, user_id: int):
        """Delete user and all associated data"""
        await self.db.users.delete_one({"user_id": user_id})
        await self.db.daily_logs.delete_many({"user_id": user_id})
        await self.db.rank_history.delete_many({"user_id": user_id})
    
    # ==================== DAILY LOGS OPERATIONS ====================
    
    async def log_hours(self, user_id: int, date_str: str, hours: float, notes: str = "") -> Dict:
        """Log study hours for a specific date"""
        log_data = {
            "user_id": user_id,
            "date": date_str,
            "hours": hours,
            "focus_sessions": 0,
            "notes": notes,
            "logged_at": datetime.utcnow()
        }
        
        # Upsert (update if exists, insert if not)
        result = await self.db.daily_logs.update_one(
            {"user_id": user_id, "date": date_str},
            {"$inc": {"hours": hours}, "$set": {"notes": notes, "logged_at": datetime.utcnow()}},
            upsert=True
        )
        
        return log_data
    
    async def get_daily_log(self, user_id: int, date_str: str) -> Optional[Dict]:
        """Get daily log for a specific date"""
        return await self.db.daily_logs.find_one({"user_id": user_id, "date": date_str})
    
    async def get_user_logs(self, user_id: int, limit: int = 30) -> List[Dict]:
        """Get user's recent logs"""
        cursor = self.db.daily_logs.find({"user_id": user_id}).sort("date", -1).limit(limit)
        return await cursor.to_list(length=limit)
    
    async def increment_focus_sessions(self, user_id: int, date_str: str):
        """Increment focus session count for a date"""
        await self.db.daily_logs.update_one(
            {"user_id": user_id, "date": date_str},
            {"$inc": {"focus_sessions": 1}},
            upsert=True
        )
    
    # ==================== RANK OPERATIONS ====================
    
    async def update_rank(self, user_id: int, new_rank: Dict, reason: str = "progression"):
        """Update user rank and log history"""
        user = await self.get_user(user_id)
        old_rank = user.get("rank", {}).get("title", "Unknown")
        
        # Update user rank
        await self.update_user(user_id, {"rank": new_rank})
        
        # Log rank history
        await self.db.rank_history.insert_one({
            "user_id": user_id,
            "date": datetime.utcnow(),
            "old_rank": old_rank,
            "new_rank": new_rank["title"],
            "reason": reason
        })
    
    async def get_rank_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user's rank history"""
        cursor = self.db.rank_history.find({"user_id": user_id}).sort("date", -1).limit(limit)
        return await cursor.to_list(length=limit)
    
    # ==================== LEADERBOARD OPERATIONS ====================
    
    async def get_monthly_leaderboard(self, year_month: str, limit: int = 10) -> List[Dict]:
        """Get monthly leaderboard using aggregation"""
        pipeline = [
            {
                "$match": {
                    "date": {"$regex": f"^{year_month}"}
                }
            },
            {
                "$group": {
                    "_id": "$user_id",
                    "total_hours": {"$sum": "$hours"}
                }
            },
            {
                "$sort": {"total_hours": -1}
            },
            {
                "$limit": limit
            }
        ]
        
        results = await self.db.daily_logs.aggregate(pipeline).to_list(length=limit)
        
        # Enrich with user data
        leaderboard = []
        for idx, result in enumerate(results, 1):
            user = await self.get_user(result["_id"])
            if user:
                leaderboard.append({
                    "rank_position": idx,
                    "user_id": user["user_id"],
                    "username": user["username"],
                    "rank": user["rank"],
                    "total_hours": round(result["total_hours"], 1)
                })
        
        return leaderboard
    
    async def get_lifetime_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get lifetime leaderboard"""
        cursor = self.db.users.find().sort("total_lifetime_hours", -1).limit(limit)
        users = await cursor.to_list(length=limit)
        
        leaderboard = []
        for idx, user in enumerate(users, 1):
            leaderboard.append({
                "rank_position": idx,
                "user_id": user["user_id"],
                "username": user["username"],
                "rank": user["rank"],
                "total_hours": round(user["total_lifetime_hours"], 1)
            })
        
        return leaderboard
    
    async def save_leaderboard_snapshot(self, leaderboard_type: str, period: str, data: List[Dict]):
        """Save leaderboard snapshot"""
        await self.db.leaderboards.update_one(
            {"type": leaderboard_type, "period": period},
            {"$set": {"data": data, "updated_at": datetime.utcnow()}},
            upsert=True
        )
    
    # ==================== CAMPAIGN OPERATIONS ====================
    
    async def create_campaign(self, name: str, start_date: str, targets: List[Dict]) -> str:
        """Create a new campaign"""
        campaign = {
            "name": name,
            "start_date": start_date,
            "targets": targets,
            "created_at": datetime.utcnow()
        }
        result = await self.db.campaigns.insert_one(campaign)
        return str(result.inserted_id)
    
    async def get_campaign(self, campaign_id: str) -> Optional[Dict]:
        """Get campaign by ID"""
        from bson import ObjectId
        return await self.db.campaigns.find_one({"_id": ObjectId(campaign_id)})
    
    async def get_active_campaigns(self) -> List[Dict]:
        """Get all active campaigns"""
        cursor = self.db.campaigns.find().sort("created_at", -1)
        return await cursor.to_list(length=100)
    
    # ==================== CHALLENGE OPERATIONS ====================
    
    async def create_challenge(self, title: str, start_date: str, end_date: str, target_hours: float) -> str:
        """Create a new challenge"""
        challenge = {
            "title": title,
            "start_date": start_date,
            "end_date": end_date,
            "target_hours": target_hours,
            "participants": [],
            "results": {},
            "created_at": datetime.utcnow()
        }
        result = await self.db.challenges.insert_one(challenge)
        return str(result.inserted_id)
    
    async def get_challenge(self, challenge_id: str) -> Optional[Dict]:
        """Get challenge by ID"""
        from bson import ObjectId
        return await self.db.challenges.find_one({"_id": ObjectId(challenge_id)})
    
    async def join_challenge(self, challenge_id: str, user_id: int):
        """Add user to challenge participants"""
        from bson import ObjectId
        await self.db.challenges.update_one(
            {"_id": ObjectId(challenge_id)},
            {"$addToSet": {"participants": user_id}}
        )
    
    async def get_active_challenges(self) -> List[Dict]:
        """Get all active challenges"""
        cursor = self.db.challenges.find().sort("created_at", -1)
        return await cursor.to_list(length=100)
    
    # ==================== SQUAD OPERATIONS ====================
    
    async def create_squad(self, name: str, creator_id: int) -> str:
        """Create a new squad"""
        squad = {
            "name": name,
            "members": [creator_id],
            "created_at": datetime.utcnow()
        }
        result = await self.db.squads.insert_one(squad)
        return str(result.inserted_id)
    
    async def get_squad(self, squad_id: str) -> Optional[Dict]:
        """Get squad by ID"""
        from bson import ObjectId
        return await self.db.squads.find_one({"_id": ObjectId(squad_id)})
    
    async def add_squad_member(self, squad_id: str, user_id: int):
        """Add member to squad"""
        from bson import ObjectId
        await self.db.squads.update_one(
            {"_id": ObjectId(squad_id)},
            {"$addToSet": {"members": user_id}}
        )
    
    # ==================== UTILITY OPERATIONS ====================
    
    async def get_inactive_users(self, days: int) -> List[Dict]:
        """Get users inactive for specified days"""
        from datetime import timedelta
        cutoff_date = (datetime.utcnow() - timedelta(days=days)).date()
        
        cursor = self.db.users.find({
            "last_active_date": {"$lt": cutoff_date.isoformat()}
        })
        return await cursor.to_list(length=1000)
    
    async def get_all_users(self) -> List[Dict]:
        """Get all users"""
        cursor = self.db.users.find()
        return await cursor.to_list(length=10000)
    
    # ==================== MODULE OPERATIONS ====================
    
    # Bot Config Operations
    async def get_config(self, key: str, default=None):
        """Get configuration value"""
        config = await self.db.bot_config.find_one({"key": key})
        return config.get("value", default) if config else default
    
    async def set_config(self, key: str, value):
        """Set configuration value"""
        await self.db.bot_config.update_one(
            {"key": key},
            {"$set": {"value": value, "updated_at": datetime.utcnow()}},
            upsert=True
        )
    
    # Mission Operations (MODULE 4)
    async def create_mission(self, title: str, week_range: str, target_hours: float, reward_xp: int, badge_emoji: str) -> str:
        """Create a weekly mission"""
        mission = {
            "title": title,
            "week_range": week_range,
            "target_hours": target_hours,
            "reward_xp": reward_xp,
            "badge_emoji": badge_emoji,
            "participants": {},
            "created_at": datetime.utcnow()
        }
        result = await self.db.missions.insert_one(mission)
        return str(result.inserted_id)
    
    async def get_active_mission(self, week_range: str) -> Optional[Dict]:
        """Get active mission for a week"""
        return await self.db.missions.find_one({"week_range": week_range})
    
    async def update_mission_progress(self, mission_id: str, user_id: int, hours: float):
        """Update user's mission progress"""
        from bson import ObjectId
        await self.db.missions.update_one(
            {"_id": ObjectId(mission_id)},
            {"$set": {f"participants.{user_id}": hours}}
        )
    
    # Duel Operations (MODULE 5)
    async def create_duel(self, challenger_id: int, opponent_id: int, duration_minutes: int) -> str:
        """Create a study duel"""
        duel = {
            "challenger_id": challenger_id,
            "opponent_id": opponent_id,
            "duration_minutes": duration_minutes,
            "status": "pending",
            "participants": [challenger_id, opponent_id],
            "start_time": None,
            "end_time": None,
            "winner_id": None,
            "created_at": datetime.utcnow()
        }
        result = await self.db.duels.insert_one(duel)
        return str(result.inserted_id)
    
    async def get_duel(self, duel_id: str) -> Optional[Dict]:
        """Get duel by ID"""
        from bson import ObjectId
        return await self.db.duels.find_one({"_id": ObjectId(duel_id)})
    
    async def update_duel(self, duel_id: str, update_data: Dict):
        """Update duel data"""
        from bson import ObjectId
        await self.db.duels.update_one(
            {"_id": ObjectId(duel_id)},
            {"$set": update_data}
        )
    
    async def get_user_duels(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user's recent duels"""
        cursor = self.db.duels.find(
            {"participants": user_id}
        ).sort("created_at", -1).limit(limit)
        return await cursor.to_list(length=limit)
    
    # Rest Days Operations (MODULE 6)
    async def log_rest_day(self, user_id: int, date_str: str):
        """Log a rest day for user"""
        await self.db.rest_days.insert_one({
            "user_id": user_id,
            "date": date_str,
            "logged_at": datetime.utcnow()
        })
    
    async def get_rest_days_count(self, user_id: int, year_month: str) -> int:
        """Get count of rest days for a month"""
        count = await self.db.rest_days.count_documents({
            "user_id": user_id,
            "date": {"$regex": f"^{year_month}"}
        })
        return count
    
    async def is_rest_day(self, user_id: int, date_str: str) -> bool:
        """Check if a date is marked as rest day"""
        rest_day = await self.db.rest_days.find_one({
            "user_id": user_id,
            "date": date_str
        })
        return rest_day is not None
    
    # Power Cards Operations (MODULE 11)
    async def grant_power_card(self, user_id: int, card_name: str, card_data: Dict):
        """Grant a power card to user"""
        await self.db.power_cards.insert_one({
            "user_id": user_id,
            "card_name": card_name,
            "card_data": card_data,
            "status": "active",
            "granted_at": datetime.utcnow()
        })
    
    async def get_user_power_cards(self, user_id: int) -> List[Dict]:
        """Get user's active power cards"""
        cursor = self.db.power_cards.find({
            "user_id": user_id,
            "status": "active"
        })
        return await cursor.to_list(length=100)
    
    async def use_power_card(self, card_id: str):
        """Mark power card as used"""
        from bson import ObjectId
        await self.db.power_cards.update_one(
            {"_id": ObjectId(card_id)},
            {"$set": {"status": "used", "used_at": datetime.utcnow()}}
        )
    
    # Secret Missions Operations (MODULE 15)
    async def create_secret_mission(self, user_id: int, title: str, description: str, reward_coins: int, reward_badge: str):
        """Create a secret mission for user"""
        mission = {
            "user_id": user_id,
            "title": title,
            "description": description,
            "reward_coins": reward_coins,
            "reward_badge": reward_badge,
            "status": "active",
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(hours=24)
        }
        result = await self.db.secret_missions.insert_one(mission)
        return str(result.inserted_id)
    
    async def get_active_secret_missions(self, user_id: int) -> List[Dict]:
        """Get user's active secret missions"""
        cursor = self.db.secret_missions.find({
            "user_id": user_id,
            "status": "active",
            "expires_at": {"$gt": datetime.utcnow()}
        })
        return await cursor.to_list(length=10)
    
    async def complete_secret_mission(self, mission_id: str):
        """Mark secret mission as completed"""
        from bson import ObjectId
        await self.db.secret_missions.update_one(
            {"_id": ObjectId(mission_id)},
            {"$set": {"status": "completed", "completed_at": datetime.utcnow()}}
        )
    
    # Analytics Operations (MODULE 10)
    async def get_user_insights(self, user_id: int, year_month: str) -> Dict:
        """Get user insights for a month using aggregation"""
        # Best hour analysis
        pipeline_hour = [
            {
                "$match": {
                    "user_id": user_id,
                    "date": {"$regex": f"^{year_month}"}
                }
            },
            {
                "$group": {
                    "_id": None,
                    "total_hours": {"$sum": "$hours"},
                    "avg_hours": {"$avg": "$hours"},
                    "days_logged": {"$sum": 1}
                }
            }
        ]
        
        result = await self.db.daily_logs.aggregate(pipeline_hour).to_list(length=1)
        
        # Day of week analysis
        pipeline_dow = [
            {
                "$match": {
                    "user_id": user_id,
                    "date": {"$regex": f"^{year_month}"}
                }
            }
        ]
        
        logs = await self.db.daily_logs.aggregate(pipeline_dow).to_list(length=100)
        
        return {
            "monthly_stats": result[0] if result else {},
            "daily_logs": logs
        }
    
    async def get_hall_of_fame(self, date_str: str, limit: int = 10) -> List[Dict]:
        """Get top users for a specific date"""
        logs = await self.db.daily_logs.find({"date": date_str}).sort("hours", -1).limit(limit).to_list(length=limit)
        
        result = []
        for log in logs:
            user = await self.get_user(log["user_id"])
            if user:
                result.append({
                    "user_id": user["user_id"],
                    "username": user["username"],
                    "hours": log["hours"],
                    "streak": user.get("streak", 0)
                })
        
        return result


# Global database instance
db = Database()
