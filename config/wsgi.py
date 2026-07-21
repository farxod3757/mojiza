import os
import threading
import asyncio
import logging

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_wsgi_application()

logger = logging.getLogger("telegram_bot")


def _run_bot():
    """Telegram botni alohida oqimda (thread) ishga tushiradi."""
    try:
        from bot.main import main
        asyncio.run(main())
    except Exception:
        logger.exception("Bot ishga tushirishda xatolik yuz berdi")


# Bot faqat haqiqiy serverda (gunicorn ishga tushganda) faollashadi,
# migrate/collectstatic kabi buyruqlar paytida ishga tushmaydi.
if os.environ.get("RUN_BOT_IN_WEB", "False") == "True":
    bot_thread = threading.Thread(target=_run_bot, daemon=True)
    bot_thread.start()