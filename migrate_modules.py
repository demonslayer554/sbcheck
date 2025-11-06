"""
Migration Script for Extended Modules
Adds new fields to existing users without breaking anything
"""
import asyncio
import logging
from database import db
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def migrate_users():
    """Add new fields to all existing users"""
    logger.info("🔄 Starting user migration...")
    
    await db.connect()
    
    users = await db.get_all_users()
    logger.info(f"Found {len(users)} users to migrate")
    
    migrated_count = 0
    
    for user in users:
        user_id = user["user_id"]
        
        # Prepare update data with new fields (only if not exists)
        update_data = {}
        
        # MODULE 1: RES
        if "rank_efficiency_score" not in user:
            update_data["rank_efficiency_score"] = 0.0
        if "consistency_rate" not in user:
            update_data["consistency_rate"] = 0.0
        
        # MODULE 2: Discipline Shield
        if "shield_active" not in user:
            update_data["shield_active"] = False
        if "shield_last_used" not in user:
            update_data["shield_last_used"] = None
        
        # MODULE 7: Momentum
        if "momentum_active" not in user:
            update_data["momentum_active"] = False
        if "momentum_days_remaining" not in user:
            update_data["momentum_days_remaining"] = 0
        if "momentum_activated_at" not in user:
            update_data["momentum_activated_at"] = None
        
        # MODULE 8: Coins
        if "discipline_coins" not in user:
            update_data["discipline_coins"] = 0
        if "extra_rest_passes" not in user:
            update_data["extra_rest_passes"] = 0
        if "xp_boost_active" not in user:
            update_data["xp_boost_active"] = False
        if "xp_boost_expires" not in user:
            update_data["xp_boost_expires"] = None
        
        # MODULE 9: Badges (already exists, but ensure it's a list)
        if "badges" not in user:
            update_data["badges"] = []
        
        # Competitive stats
        if "challenges_won" not in user:
            update_data["challenges_won"] = 0
        if "duels_won" not in user:
            update_data["duels_won"] = 0
        
        # Update user if there are changes
        if update_data:
            await db.update_user(user_id, update_data)
            migrated_count += 1
            logger.info(f"✅ Migrated user {user_id}")
    
    logger.info(f"✅ Migration complete! Updated {migrated_count} users")
    
    await db.close()


async def initialize_bot_config():
    """Initialize bot configuration with default values"""
    logger.info("🔄 Initializing bot configuration...")
    
    await db.connect()
    
    # Set default module states (all enabled)
    modules = [
        "res", "shield", "ritual", "missions", "duels",
        "restday", "momentum", "coins", "badges", "insights",
        "powercards", "hall", "graph", "secret_missions"
    ]
    
    for module in modules:
        config_key = f"module_{module}_enabled"
        existing = await db.get_config(config_key)
        
        if existing is None:
            await db.set_config(config_key, True)
            logger.info(f"✅ Enabled module: {module}")
    
    # Set other defaults
    if await db.get_config("hall_of_fame_channel") is None:
        await db.set_config("hall_of_fame_channel", None)
        logger.info("✅ Initialized hall_of_fame_channel config")
    
    logger.info("✅ Bot configuration initialized")
    
    await db.close()


async def create_indexes():
    """Ensure all indexes are created"""
    logger.info("🔄 Creating database indexes...")
    
    await db.connect()
    await db._create_indexes()
    
    logger.info("✅ Indexes created")
    
    await db.close()


async def main():
    """Run all migrations"""
    logger.info("🚀 Starting migration process...")
    
    try:
        await create_indexes()
        await initialize_bot_config()
        await migrate_users()
        
        logger.info("🎉 All migrations completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
