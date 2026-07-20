"""Administratorga murojaat yuborish handleri (oddiy FSM holati bilan).

Ota-ona uchun murojaat feedback.Feedback modeliga yoziladi (saytdagi
"Murojaatlar" bo'limida ko'rinadi). Tarbiyachi uchun esa murojaat
sayt ichidagi Tarbiyachi <-> Administrator chatiga (chat.Conversation)
yoziladi — shu orqali ikkala tizim (sayt va bot) bitta manba asosida
to'liq sinxron ishlaydi (2.2-band talabi)."""
import logging
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message
from asgiref.sync import sync_to_async

from bot.keyboards import menu_for_role, cancel_keyboard

logger = logging.getLogger("telegram_bot")
router = Router()


class FeedbackStates(StatesGroup):
    waiting_message = State()


@sync_to_async
def get_user(telegram_id):
    from accounts.models import User
    return User.objects.filter(telegram_id=telegram_id).first()


@sync_to_async
def save_feedback(user, text):
    from accounts.models import User

    if user.role == User.Role.TEACHER:
        from chat.models import Conversation
        from chat.services import get_or_create_teacher_admin_conversation
        conversation = get_or_create_teacher_admin_conversation(user)
        conversation.messages.create(sender=user, text=text)
        return conversation

    from feedback.models import Feedback
    return Feedback.objects.create(
        parent=user, kind=Feedback.Kind.COMPLAINT,
        subject="Telegram bot orqali murojaat",
        message=text,
    )


@router.message(F.text == "✉️ Administratorga murojaat")
async def start_feedback(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("Avval telefon raqamingizni ulashing: /start")
        return
    await state.set_state(FeedbackStates.waiting_message)
    await message.answer(
        "Murojaatingizni yozing (bekor qilish uchun tugmani bosing):",
        reply_markup=cancel_keyboard(),
    )


@router.message(FeedbackStates.waiting_message, F.text == "❌ Bekor qilish")
async def cancel_feedback(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    await state.clear()
    await message.answer("Bekor qilindi.", reply_markup=menu_for_role(user.role if user else "parent"))


@router.message(FeedbackStates.waiting_message)
async def save_feedback_message(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    await save_feedback(user, message.text)
    await state.clear()
    logger.info("Bot orqali murojaat yuborildi: %s", user.username if user else message.from_user.id)
    await message.answer(
        "Murojaatingiz yuborildi! Administrator tez orada javob beradi. ✅",
        reply_markup=menu_for_role(user.role),
    )
