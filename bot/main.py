"""
Telegram bot ishga tushirish nuqtasi.
Ishlatish: python bot/main.py  (loyiha papkasi ildizidan)
"""
import bot.django_setup  # noqa: F401 — Django ORM'ni ishga tushiradi (birinchi import bo'lishi shart)

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from django.conf import settings

from bot.handlers import start, children, payments, notifications_news, feedback, gallery, games

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("telegram_bot")


async def main():
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN aniqlanmagan! .env faylini tekshiring.")
        return

    bot = Bot(
        token=settings.TELEGRAM_BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Tartib muhim: feedback va games (FSM holatlari) boshqa oddiy matn handlerlaridan oldin bo'lishi kerak
    dp.include_router(feedback.router)
    dp.include_router(games.router)
    dp.include_router(start.router)
    dp.include_router(children.router)
    dp.include_router(payments.router)
    dp.include_router(gallery.router)
    dp.include_router(notifications_news.router)

    logger.info("Bot ishga tushdi...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, handle_signals=False)


if __name__ == "__main__":
    asyncio.run(main())
