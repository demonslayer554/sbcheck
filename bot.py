"""
StudyBuddyBot - Main Bot Application
A production-grade Telegram bot for gamified study tracking
"""
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

import config
from database import db
from scheduler import init_scheduler
from handlers import user_commands, leaderboard, challenges, admin_commands, extended_commands, extended_admin

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Actions on bot startup"""
    logger.info("🚀 Starting StudyBuddyBot...")
    
    # Connect to database
    await db.connect()
    
    # Initialize scheduler
    scheduler = init_scheduler(bot)
    scheduler.start()
    
    logger.info("✅ Bot started successfully!")


async def on_shutdown(bot: Bot):
    """Actions on bot shutdown"""
    logger.info("🛑 Shutting down bot...")
    
    # Close database connection
    await db.close()
    
    logger.info("✅ Bot shutdown complete")


async def main():
    """Main bot function"""
    # Validate configuration
    if not config.BOT_TOKEN:
        logger.error("❌ BOT_TOKEN not found in environment variables!")
        sys.exit(1)
    
    if not config.MONGO_URI:
        logger.error("❌ MONGO_URI not found in environment variables!")
        sys.exit(1)
    
    # Initialize bot and dispatcher
    bot = Bot(
        token=config.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    
    # Register routers
    dp.include_router(user_commands.router)
    dp.include_router(leaderboard.router)
    dp.include_router(challenges.router)
    dp.include_router(admin_commands.router)
    dp.include_router(extended_commands.router)
    dp.include_router(extended_admin.router)
    
    # Register startup/shutdown handlers
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Start polling
    try:
        logger.info("🔄 Starting polling...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"❌ Error during polling: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
