"""Botning barcha reply va inline klaviaturalari."""
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton,
)


def contact_request_keyboard() -> ReplyKeyboardMarkup:
    """Foydalanuvchi telefon raqamini ulashishi uchun (akkountni aniqlash)."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Raqamni ulashish", request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True,
    )


def parent_menu_keyboard() -> ReplyKeyboardMarkup:
    """Ota-ona uchun asosiy menyu (2.1-band: faqat ota-onaga tegishli bo'limlar)."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👶 Farzandlarim"), KeyboardButton(text="💳 To'lov holati")],
            [KeyboardButton(text="🖼 Rasmlar"), KeyboardButton(text="🎥 Videolar")],
            [KeyboardButton(text="🔔 Bildirishnomalar"), KeyboardButton(text="📰 Yangiliklar")],
            [KeyboardButton(text="🎮 O'yinlar"), KeyboardButton(text="🏆 Ballarim")],
            [KeyboardButton(text="💸 Chegirmam")],
            [KeyboardButton(text="✉️ Administratorga murojaat")],
            [KeyboardButton(text="🌐 Saytga kirish")],
        ],
        resize_keyboard=True,
    )


def teacher_menu_keyboard() -> ReplyKeyboardMarkup:
    """Tarbiyachi uchun asosiy menyu (2.1-band: Administrator paneli bot ichida umuman yo'q)."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👶 Mening guruhim")],
            [KeyboardButton(text="🔔 Menga yuborilgan e'lonlar")],
            [KeyboardButton(text="✉️ Administratorga murojaat")],
            [KeyboardButton(text="🌐 Saytga kirish")],
        ],
        resize_keyboard=True,
    )


def menu_for_role(role: str) -> ReplyKeyboardMarkup:
    """Rolga mos asosiy menyuni qaytaradi. Administrator uchun bot paneli mavjud emas."""
    if role == "teacher":
        return teacher_menu_keyboard()
    return parent_menu_keyboard()


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Eskirgan: moslik uchun qoldirilgan — endi o'rniga parent_menu_keyboard() ishlatiladi."""
    return parent_menu_keyboard()


def site_link_keyboard(url: str) -> InlineKeyboardMarkup:
    """'🌐 Saytga kirish' bosilganda ko'rsatiladigan xavfsiz, bir martalik kirish tugmasi."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌐 Saytga kirish (xavfsiz havola)", url=url)],
    ])


def cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Bekor qilish")]], resize_keyboard=True,
    )
