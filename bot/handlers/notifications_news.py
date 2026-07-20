"""Bildirishnomalar va yangiliklarni ko'rsatuvchi handler."""
import logging
from aiogram import Router, F
from aiogram.types import Message
from asgiref.sync import sync_to_async

logger = logging.getLogger("telegram_bot")
router = Router()


@sync_to_async
def get_notifications(telegram_id):
    from accounts.models import User
    from notifications.models import Notification

    user = User.objects.filter(telegram_id=telegram_id).first()
    if not user:
        return None, []
    items = list(Notification.objects.filter(recipient=user)[:5])
    Notification.objects.filter(recipient=user, is_read=False).update(is_read=True)
    return user, items


@router.message(F.text.in_({"🔔 Bildirishnomalar", "🔔 Menga yuborilgan e'lonlar"}))
async def notifications_handler(message: Message):
    user, items = await get_notifications(message.from_user.id)
    if not user:
        await message.answer("Avval telefon raqamingizni ulashing: /start")
        return
    if not items:
        await message.answer("Hozircha bildirishnoma yo'q.")
        return
    for n in items:
        await message.answer(f"🔔 <b>{n.title}</b>\n{n.message}")


@sync_to_async
def get_news(telegram_id):
    from accounts.models import User
    from news.models import News

    user = User.objects.filter(telegram_id=telegram_id).first()
    if not user:
        return None, []
    items = list(News.objects.filter(is_published=True)[:5])
    return user, items


@router.message(F.text == "📰 Yangiliklar")
async def news_handler(message: Message):
    user, items = await get_news(message.from_user.id)
    if not user:
        await message.answer("Avval telefon raqamingizni ulashing: /start")
        return
    if not items:
        await message.answer("Hozircha yangiliklar yo'q.")
        return
    for item in items:
        await message.answer(f"📰 <b>{item.title}</b>\n{item.content[:300]}")
