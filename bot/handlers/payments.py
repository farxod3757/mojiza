"""To'lov holatini ko'rsatuvchi handler (faqat ota-ona uchun — 4-bosqich: rol tekshiruvi)."""
import logging
from aiogram import Router, F
from aiogram.types import Message
from asgiref.sync import sync_to_async

logger = logging.getLogger("telegram_bot")
router = Router()

ACCESS_DENIED = "⛔ Sizda ushbu bo'limga kirish huquqi mavjud emas."


@sync_to_async
def get_invoices(telegram_id):
    from accounts.models import User
    from payments.models import Invoice

    user = User.objects.filter(telegram_id=telegram_id, role=User.Role.PARENT).first()
    if not user:
        return None, []
    invoices = list(Invoice.objects.filter(child__parent=user).select_related("child").order_by("-month")[:5])
    return user, invoices


@router.message(F.text == "💳 To'lov holati")
async def payment_status(message: Message):
    user, invoices = await get_invoices(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return
    if not invoices:
        await message.answer("Hozircha to'lov hisobi mavjud emas.")
        return

    for inv in invoices:
        text = (
            f"💳 <b>{inv.child.full_name}</b> — {inv.month}\n"
            f"Jami: {inv.total_amount} so'm\n"
            f"To'langan: {inv.paid_amount} so'm\n"
            f"Qolgan: {inv.remaining_amount} so'm\n"
            f"Holati: <b>{inv.status_display}</b>"
        )
        await message.answer(text)
