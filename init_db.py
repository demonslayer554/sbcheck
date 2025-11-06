"""
Database initialization script
Run this to set up MongoDB collections and indexes
"""
import asyncio
import logging
from database import db
from config import RANKS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_database():
    """Initialize database with collections and indexes"""
    logger.info("🔧 Initializing database...")
    
    try:
        # Connect to database
        await db.connect()
        
        # Create collections if they don't exist
        collections = await db.db.list_collection_names()
        
        required_collections = [
            "users",
            "daily_logs",
            "rank_history",
            "campaigns",
            "challenges",
            "squads",
            "leaderboards"
        ]
        
        for collection in required_collections:
            if collection not in collections:
                await db.db.create_collection(collection)
                logger.info(f"✅ Created collection: {collection}")
            else:
                logger.info(f"✓ Collection exists: {collection}")
        
        # Insert rank configuration (optional)
        ranks_collection = await db.db.list_collection_names()
        if "ranks_config" not in ranks_collection:
            await db.db.create_collection("ranks_config")
            await db.db.ranks_config.insert_one({
                "version": "1.0",
                "ranks": RANKS,
                "updated_at": "2025-01-01"
            })
            logger.info("✅ Inserted rank configuration")
        
        # Verify indexes
        logger.info("\n📊 Verifying indexes...")
        
        # Users indexes
        user_indexes = await db.db.users.index_information()
        logger.info(f"Users indexes: {list(user_indexes.keys())}")
        
        # Daily logs indexes
        logs_indexes = await db.db.daily_logs.index_information()
        logger.info(f"Daily logs indexes: {list(logs_indexes.keys())}")
        
        logger.info("\n✅ Database initialization complete!")
        logger.info("\n🚀 You can now start the bot with: python bot.py")
        
    except Exception as e:
        logger.error(f"❌ Error initializing database: {e}")
        raise
    finally:
        await db.close()


async def reset_database():
    """⚠️ WARNING: This will delete all data!"""
    logger.warning("⚠️ WARNING: This will delete ALL data from the database!")
    response = input("Type 'DELETE ALL DATA' to confirm: ")
    
    if response != "DELETE ALL DATA":
        logger.info("❌ Reset cancelled")
        return
    
    try:
        await db.connect()
        
        # Drop all collections
        collections = await db.db.list_collection_names()
        for collection in collections:
            await db.db[collection].drop()
            logger.info(f"🗑️ Dropped collection: {collection}")
        
        logger.info("✅ Database reset complete")
        logger.info("Run init_database() to recreate collections")
        
    except Exception as e:
        logger.error(f"❌ Error resetting database: {e}")
    finally:
        await db.close()


async def show_stats():
    """Show database statistics"""
    try:
        await db.connect()
        
        logger.info("\n📊 Database Statistics\n")
        
        # Count documents in each collection
        collections = await db.db.list_collection_names()
        
        for collection in collections:
            count = await db.db[collection].count_documents({})
            logger.info(f"{collection}: {count} documents")
        
        # Show sample user if exists
        sample_user = await db.db.users.find_one()
        if sample_user:
            logger.info(f"\n👤 Sample User:")
            logger.info(f"  User ID: {sample_user.get('user_id')}")
            logger.info(f"  Username: {sample_user.get('username')}")
            logger.info(f"  Rank: {sample_user.get('rank', {}).get('title')}")
            logger.info(f"  Total Hours: {sample_user.get('total_lifetime_hours')}")
        
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
    finally:
        await db.close()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "init":
            asyncio.run(init_database())
        elif command == "reset":
            asyncio.run(reset_database())
        elif command == "stats":
            asyncio.run(show_stats())
        else:
            print("Usage:")
            print("  python init_db.py init   - Initialize database")
            print("  python init_db.py stats  - Show statistics")
            print("  python init_db.py reset  - Reset database (⚠️ DELETES ALL DATA)")
    else:
        asyncio.run(init_database())
