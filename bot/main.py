import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import settings
from bot.database.database import init_db
from bot.middlewares.db_middleware import DbSessionMiddleware
from bot.handlers.start import router as start_router
from bot.handlers.text import router as text_router
from bot.handlers.categories import router as categories_router
from bot.handlers.actions import router as actions_router
from bot.handlers.media import router as media_router
from bot.admin.panel import router as admin_router


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    await init_db()
    bot = Bot(settings.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())
    dp.message.middleware(DbSessionMiddleware())
    dp.callback_query.middleware(DbSessionMiddleware())
    dp.include_router(start_router)
    dp.include_router(text_router)
    dp.include_router(categories_router)
    dp.include_router(actions_router)
    dp.include_router(media_router)
    dp.include_router(admin_router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
