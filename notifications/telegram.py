"""
Saytdan Telegram botga real push xabar yuborish uchun yengil yordamchi.
Qo'shimcha kutubxona (masalan requests) talab qilmaslik uchun standart
kutubxona (urllib) ishlatiladi — aiogram botning polling jarayoniga
hech qanday bog'liqligi yo'q, shuning uchun bot ishlamayotgan bo'lsa ham
sayt funksiyalari buzilmaydi.

Bu funksiya har doim "best-effort" tarzda ishlaydi: xatolik yuz bersa,
faqat log yoziladi, lekin foydalanuvchiga ko'rinadigan xatolik chiqmaydi
(sayt ichidagi bildirishnoma/chat funksiyasi bunga bog'liq bo'lmasligi kerak).
"""
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings

logger = logging.getLogger("mojiza")

TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/sendMessage"


def send_telegram_message(telegram_id, text):
    """Berilgan Telegram ID'ga xabar yuboradi. Muvaffaqiyat holatini qaytaradi (bool)."""
    token = getattr(settings, "TELEGRAM_BOT_TOKEN", "")
    if not token or not telegram_id:
        return False

    url = TELEGRAM_API_URL.format(token=token)
    payload = json.dumps({
        "chat_id": telegram_id,
        "text": text,
        "parse_mode": "HTML",
    }).encode("utf-8")

    request = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status == 200
    except (urllib.error.URLError, TimeoutError) as exc:
        logger.warning("Telegram xabar yuborilmadi (telegram_id=%s): %s", telegram_id, exc)
        return False


def push_notification(notification):
    """Notification obyektini Telegram botga push qiladi (recipient ulangan bo'lsa)."""
    recipient = notification.recipient
    if not recipient or not recipient.telegram_id:
        return False
    text = f"🔔 <b>{notification.title}</b>\n{notification.message}"
    return send_telegram_message(recipient.telegram_id, text)
