"""Farzandlar haqidagi ma'lumotlarni ko'rsatuvchi handler (ota-ona) va
tarbiyachining o'z guruhidagi bolalar ro'yxati (tarbiyachi)."""
import logging
from aiogram import Router, F
from aiogram.types import Message
from asgiref.sync import sync_to_async

logger = logging.getLogger("telegram_bot")
router = Router()

ACCESS_DENIED = "⛔ Sizda ushbu bo'limga kirish huquqi mavjud emas."


@sync_to_async
def get_user_and_children(telegram_id):
    from accounts.models import User
    from children.models import Child

    user = User.objects.filter(telegram_id=telegram_id, role=User.Role.PARENT).first()
    if not user:
        return None, []
    children = list(Child.objects.filter(parent=user, is_active=True).select_related("group", "teacher"))
    return user, children


@router.message(F.text == "👶 Farzandlarim")
async def my_children(message: Message):
    user, children = await get_user_and_children(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return
    if not children:
        await message.answer("Sizga hali farzand biriktirilmagan.")
        return

    for child in children:
        text = (
            f"👶 <b>{child.full_name}</b>\n"
            f"Yoshi: {child.age}\n"
            f"Guruhi: {child.group.name if child.group else '—'}\n"
            f"Tarbiyachisi: {child.teacher.get_full_name() if child.teacher else '—'}"
        )
        await message.answer(text)


@sync_to_async
def get_teacher_and_group_children(telegram_id):
    from accounts.models import User
    from children.models import Child
    from django.db.models import Q

    user = User.objects.filter(telegram_id=telegram_id, role=User.Role.TEACHER).first()
    if not user:
        return None, []
    children = list(
        Child.objects.filter(Q(teacher=user) | Q(group__teacher=user), is_active=True)
        .select_related("group", "parent")
        .order_by("last_name", "first_name")
    )
    return user, children


@router.message(F.text == "👶 Mening guruhim")
async def my_group_children(message: Message):
    user, children = await get_teacher_and_group_children(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return
    if not children:
        await message.answer("Sizga hali guruh yoki bola biriktirilmagan.")
        return

    for child in children:
        text = (
            f"👶 <b>{child.full_name}</b>\n"
            f"Yoshi: {child.age}\n"
            f"Guruhi: {child.group.name if child.group else '—'}\n"
            f"Ota-onasi: {child.parent.get_full_name() if child.parent else '—'}"
        )
        await message.answer(text)
