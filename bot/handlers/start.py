"""Botning /start, kontakt ulash va 'Saytga kirish' handlerlari."""
import logging
import secrets

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from asgiref.sync import sync_to_async
from django.conf import settings

from bot.keyboards import contact_request_keyboard, menu_for_role, site_link_keyboard

logger = logging.getLogger("telegram_bot")
router = Router()


@sync_to_async
def find_user_by_telegram_id(telegram_id):
    from accounts.models import User
    return User.objects.filter(telegram_id=telegram_id).first()


@sync_to_async
def link_user_by_phone(telegram_id, telegram_username, phone_number):
    """
    Telefon raqami orqali foydalanuvchini (Ota-ona yoki Tarbiyachi) aniqlaydi
    va uning akkountiga shu Telegram ID'ni bog'laydi.
    """
    from accounts.models import User

    normalized = phone_number if phone_number.startswith("+") else f"+{phone_number}"
    user = User.objects.filter(phone_number=normalized).exclude(role=User.Role.ADMIN).first()
    if user:
        user.telegram_id = telegram_id
        user.telegram_username = telegram_username or ""
        user.save(update_fields=["telegram_id", "telegram_username"])
    return user


@router.message(CommandStart())
async def cmd_start(message: Message):
    user = await find_user_by_telegram_id(message.from_user.id)
    if user:
        await message.answer(
            f"Assalomu alaykum, {user.first_name or user.username}! 👋\n\n"
            "🌿 <b>Mojiza</b> bog'chasi rasmiy botiga xush kelibsiz. "
            "Quyidagi menyudan kerakli bo'limni tanlang 👇",
            reply_markup=menu_for_role(user.role),
        )
        return

    await message.answer(
        "Assalomu alaykum! 👋\n\n"
        "🌿 <b>Mojiza</b> bog'chasi rasmiy botiga xush kelibsiz.\n\n"
        "Sizni tizimda aniqlash uchun telefon raqamingizni ulashing "
        "(bu bog'chaga ro'yxatdan o'tgan raqamingiz bilan bir xil bo'lishi kerak):",
        reply_markup=contact_request_keyboard(),
    )


@router.message(F.contact)
async def handle_contact(message: Message):
    contact = message.contact
    if contact.user_id and contact.user_id != message.from_user.id:
        await message.answer("Iltimos, faqat o'zingizning raqamingizni ulashing.")
        return

    user = await link_user_by_phone(message.from_user.id, message.from_user.username, contact.phone_number)

    if not user:
        await message.answer(
            "Kechirasiz, bu telefon raqami tizimda topilmadi. "
            "Iltimos, bog'cha administratori bilan bog'laning va "
            "raqamingiz to'g'ri kiritilganini tekshiring."
        )
        return

    logger.info("Foydalanuvchi bog'landi: %s -> telegram_id=%s", user.username, message.from_user.id)
    await message.answer(
        f"Rahmat, {user.first_name or user.username}! Akkountingiz muvaffaqiyatli bog'landi. ✅",
        reply_markup=menu_for_role(user.role),
    )


@sync_to_async
def create_login_token(user):
    from accounts.models import TelegramLoginToken
    token = secrets.token_urlsafe(32)
    TelegramLoginToken.objects.create(token=token, user=user)
    return token


@router.message(F.text == "🌐 Saytga kirish")
async def open_site(message: Message):
    """
    'Saytga kirish' tugmasi bosilganda — parolni HECH QACHON ochiq matnda
    yubormasdan, bir martalik (10 daqiqa amal qiluvchi) xavfsiz havola
    yaratiladi va foydalanuvchiga yuboriladi.
    """
    user = await find_user_by_telegram_id(message.from_user.id)
    if not user:
        await message.answer("Avval telefon raqamingizni ulashing: /start")
        return

    token = await create_login_token(user)
    url = f"{settings.SITE_URL}/accounts/telegram-login/{token}/"
    await message.answer(
        "Quyidagi tugma orqali saytga xavfsiz kirishingiz mumkin.\n"
        "⚠️ Havola faqat 10 daqiqa amal qiladi va bir marta ishlatiladi.",
        reply_markup=site_link_keyboard(url),
    )
