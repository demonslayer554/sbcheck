"""
Test script for StudyBuddyBot
Run this to verify all components are working
"""
import asyncio
import logging
from datetime import datetime

from database import db
from rank_system import get_rank_by_hours, calculate_progress, format_rank_display
from utils import get_current_date, calculate_streak, validate_hours
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_database_connection():
    """Test database connection"""
    logger.info("🔍 Testing database connection...")
    try:
        await db.connect()
        logger.info("✅ Database connection successful")
        return True
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return False


async def test_user_operations():
    """Test user CRUD operations"""
    logger.info("\n🔍 Testing user operations...")
    
    test_user_id = 999999999
    
    try:
        # Create user
        user = await db.create_user(test_user_id, "test_user")
        logger.info(f"✅ Created test user: {user['username']}")
        
        # Get user
        retrieved_user = await db.get_user(test_user_id)
        assert retrieved_user is not None
        logger.info(f"✅ Retrieved user: {retrieved_user['username']}")
        
        # Update user
        await db.update_user(test_user_id, {"total_lifetime_hours": 100.0})
        updated_user = await db.get_user(test_user_id)
        assert updated_user["total_lifetime_hours"] == 100.0
        logger.info(f"✅ Updated user hours: {updated_user['total_lifetime_hours']}")
        
        # Delete user
        await db.delete_user(test_user_id)
        deleted_user = await db.get_user(test_user_id)
        assert deleted_user is None
        logger.info("✅ Deleted test user")
        
        return True
    except Exception as e:
        logger.error(f"❌ User operations failed: {e}")
        return False


async def test_logging_hours():
    """Test logging hours"""
    logger.info("\n🔍 Testing hour logging...")
    
    test_user_id = 999999998
    
    try:
        # Create user
        await db.create_user(test_user_id, "test_logger")
        
        # Log hours
        date = get_current_date()
        await db.log_hours(test_user_id, date, 5.0, "Test log")
        
        # Retrieve log
        log = await db.get_daily_log(test_user_id, date)
        assert log is not None
        assert log["hours"] >= 5.0
        logger.info(f"✅ Logged hours: {log['hours']}")
        
        # Log more hours (should increment)
        await db.log_hours(test_user_id, date, 2.0)
        log = await db.get_daily_log(test_user_id, date)
        assert log["hours"] >= 7.0
        logger.info(f"✅ Incremented hours: {log['hours']}")
        
        # Cleanup
        await db.delete_user(test_user_id)
        
        return True
    except Exception as e:
        logger.error(f"❌ Hour logging failed: {e}")
        return False


def test_rank_system():
    """Test rank system calculations"""
    logger.info("\n🔍 Testing rank system...")
    
    try:
        # Test rank progression
        test_hours = [0, 50, 100, 200, 300, 500, 800, 1200, 2000, 3000]
        
        for hours in test_hours:
            rank = get_rank_by_hours(hours)
            progress_bar, current, target, percentage = calculate_progress(hours)
            logger.info(f"  {hours} hrs → {rank['symbol']} {rank['title']} ({percentage:.1f}%)")
        
        logger.info("✅ Rank system working correctly")
        return True
    except Exception as e:
        logger.error(f"❌ Rank system failed: {e}")
        return False


def test_utilities():
    """Test utility functions"""
    logger.info("\n🔍 Testing utilities...")
    
    try:
        # Test date functions
        current_date = get_current_date()
        logger.info(f"  Current date: {current_date}")
        
        # Test streak calculation
        streak = calculate_streak("2025-01-14", "2025-01-15")
        assert streak == 1
        logger.info(f"  Streak calculation: {streak}")
        
        # Test hour validation
        assert validate_hours(5.0) == True
        assert validate_hours(25.0) == False
        assert validate_hours(0.05) == False
        logger.info("  Hour validation working")
        
        logger.info("✅ Utilities working correctly")
        return True
    except Exception as e:
        logger.error(f"❌ Utilities failed: {e}")
        return False


async def test_leaderboards():
    """Test leaderboard generation"""
    logger.info("\n🔍 Testing leaderboards...")
    
    try:
        # Create test users
        test_users = [
            (888888881, "leader1", 500.0),
            (888888882, "leader2", 300.0),
            (888888883, "leader3", 100.0),
        ]
        
        current_month = get_current_date()[:7]
        
        for user_id, username, hours in test_users:
            await db.create_user(user_id, username)
            await db.update_user(user_id, {"total_lifetime_hours": hours})
            
            # Log hours for current month
            date = get_current_date()
            await db.log_hours(user_id, date, hours)
        
        # Get lifetime leaderboard
        lifetime_board = await db.get_lifetime_leaderboard(limit=3)
        assert len(lifetime_board) >= 3
        logger.info(f"✅ Lifetime leaderboard: {len(lifetime_board)} entries")
        
        # Get monthly leaderboard
        monthly_board = await db.get_monthly_leaderboard(current_month, limit=3)
        assert len(monthly_board) >= 3
        logger.info(f"✅ Monthly leaderboard: {len(monthly_board)} entries")
        
        # Cleanup
        for user_id, _, _ in test_users:
            await db.delete_user(user_id)
        
        return True
    except Exception as e:
        logger.error(f"❌ Leaderboard test failed: {e}")
        return False


async def test_configuration():
    """Test configuration"""
    logger.info("\n🔍 Testing configuration...")
    
    try:
        assert config.BOT_TOKEN is not None, "BOT_TOKEN not set"
        assert config.MONGO_URI is not None, "MONGO_URI not set"
        assert config.ADMIN_ID > 0, "ADMIN_ID not set"
        assert len(config.RANKS) == 9, "Invalid RANKS configuration"
        
        logger.info(f"  Bot Token: {'*' * 20}{config.BOT_TOKEN[-10:]}")
        logger.info(f"  Admin ID: {config.ADMIN_ID}")
        logger.info(f"  Ranks configured: {len(config.RANKS)}")
        logger.info(f"  Inactivity days: {config.INACTIVITY_DAYS_FOR_DEMOTION}")
        
        logger.info("✅ Configuration valid")
        return True
    except AssertionError as e:
        logger.error(f"❌ Configuration invalid: {e}")
        return False


async def run_all_tests():
    """Run all tests"""
    logger.info("=" * 60)
    logger.info("🧪 StudyBuddyBot Test Suite")
    logger.info("=" * 60)
    
    results = []
    
    # Test configuration first
    results.append(("Configuration", await test_configuration()))
    
    # Test database connection
    db_connected = await test_database_connection()
    results.append(("Database Connection", db_connected))
    
    if db_connected:
        # Run database tests
        results.append(("User Operations", await test_user_operations()))
        results.append(("Hour Logging", await test_logging_hours()))
        results.append(("Leaderboards", await test_leaderboards()))
    
    # Test non-database components
    results.append(("Rank System", test_rank_system()))
    results.append(("Utilities", test_utilities()))
    
    # Close database
    await db.close()
    
    # Print summary
    logger.info("\n" + "=" * 60)
    logger.info("📊 Test Summary")
    logger.info("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{status} - {test_name}")
        if result:
            passed += 1
        else:
            failed += 1
    
    logger.info("=" * 60)
    logger.info(f"Total: {passed + failed} | Passed: {passed} | Failed: {failed}")
    
    if failed == 0:
        logger.info("\n🎉 All tests passed! Bot is ready to run.")
        logger.info("Start the bot with: python bot.py")
    else:
        logger.info(f"\n⚠️ {failed} test(s) failed. Please fix issues before running bot.")
    
    logger.info("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
