"""
Ota-onalar uchun o'yinlar bo'limi (3-bosqich):
  - Xotira o'yini (Memory, 12 karta / 6 juftlik)
  - Ketma-ketlikni eslab qolish o'yini (bosqichma-bosqich qiyinlashadigan)
Ballar `games` ilovasida saqlanadi, ulardan avtomatik chegirma hisoblanadi
(hech qachon 15% dan oshmaydi). Tarbiyachilar uchun bu bo'lim ko'rinmaydi —
tugma teacher_menu_keyboard() ichida yo'q, shu bilan birga har bir handler
ham qo'shimcha ravishda rolni tekshiradi (4-bosqich: xavfsizlik talabi).
"""
import asyncio
import logging
import random

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
)
from asgiref.sync import sync_to_async

from bot.keyboards import menu_for_role

logger = logging.getLogger("telegram_bot")
router = Router()

ACCESS_DENIED = "⛔ Sizda ushbu bo'limga kirish huquqi mavjud emas."

MEMORY_EMOJIS = ["🐶", "🐱", "🐰", "🦊", "🐻", "🐼"]  # 6 juftlik = 12 karta
SEQUENCE_EMOJIS = ["🔴", "🟢", "🔵", "🟡", "🟣", "🟠"]
SEQUENCE_MAX_LEVEL = 6


class GameStates(StatesGroup):
    memory_playing = State()
    sequence_answering = State()


@sync_to_async
def get_parent(telegram_id):
    from accounts.models import User
    return User.objects.filter(telegram_id=telegram_id, role=User.Role.PARENT).first()


@sync_to_async
def save_result(user, game_type, points):
    from games.services import record_game_result
    return record_game_result(user, game_type, points)


@sync_to_async
def get_stats_and_leaderboard(user):
    from games.models import ParentGameStats
    from games.services import monthly_leaderboard
    stats, _ = ParentGameStats.objects.get_or_create(parent=user)
    return stats, monthly_leaderboard()


@sync_to_async
def get_discount_info(user):
    from games.models import ParentGameStats, DiscountHistory
    stats, _ = ParentGameStats.objects.get_or_create(parent=user)
    history = list(DiscountHistory.objects.filter(parent=user)[:5])
    return stats, history


# ============================================================
# O'YINLAR MENYUSI
# ============================================================

@router.message(F.text == "🎮 O'yinlar")
async def games_menu(message: Message, state: FSMContext):
    user = await get_parent(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧠 Xotira o'yini", callback_data="game_start_memory")],
        [InlineKeyboardButton(text="🔢 Ketma-ketlik o'yini", callback_data="game_start_sequence")],
    ])
    await message.answer("Qaysi o'yinni o'ynaysiz? 🎮", reply_markup=kb)


# ============================================================
# XOTIRA O'YINI (MEMORY)
# ============================================================

def _build_memory_board():
    pairs = MEMORY_EMOJIS * 2
    random.shuffle(pairs)
    return pairs


def _memory_keyboard(board, revealed, matched):
    rows, row = [], []
    for i, val in enumerate(board):
        label = val if (i in matched or i in revealed) else "❓"
        row.append(InlineKeyboardButton(text=label, callback_data=f"mem_{i}"))
        if len(row) == 4:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "game_start_memory")
async def start_memory(callback: CallbackQuery, state: FSMContext):
    user = await get_parent(callback.from_user.id)
    if not user:
        await callback.answer(ACCESS_DENIED, show_alert=True)
        return
    board = _build_memory_board()
    await state.set_state(GameStates.memory_playing)
    await state.update_data(board=board, revealed=[], matched=[], first_pick=None, attempts=0)
    await callback.message.edit_text(
        "🧠 <b>Xotira o'yini</b>\nBir xil rasmli ikkita kartani toping!",
        reply_markup=_memory_keyboard(board, [], []),
    )
    await callback.answer()


@router.callback_query(GameStates.memory_playing, F.data.startswith("mem_"))
async def memory_pick(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    board, matched = data["board"], data["matched"]
    revealed, first_pick, attempts = data["revealed"], data["first_pick"], data["attempts"]

    idx = int(callback.data.split("_")[1])
    if idx in matched or idx in revealed:
        await callback.answer()
        return

    revealed = revealed + [idx]

    if first_pick is None:
        await state.update_data(revealed=revealed, first_pick=idx)
        await callback.message.edit_reply_markup(reply_markup=_memory_keyboard(board, revealed, matched))
        await callback.answer()
        return

    attempts += 1
    await callback.answer()

    if board[first_pick] == board[idx]:
        matched = matched + [first_pick, idx]
        await state.update_data(revealed=[], matched=matched, first_pick=None, attempts=attempts)
        await callback.message.edit_reply_markup(reply_markup=_memory_keyboard(board, [], matched))

        if len(matched) == len(board):
            points = max(60 - attempts * 3, 10)
            user = await get_parent(callback.from_user.id)
            stats, new_percent, changed = await save_result(user, "memory", points)
            text = (
                f"🎉 Tabriklaymiz! O'yin tugadi.\nUrinishlar soni: {attempts}\n"
                f"+{points} ball!\nJami ballaringiz: {stats.total_points}"
            )
            if changed:
                text += f"\n💸 Yangi chegirmangiz: {new_percent}%!"
            await callback.message.answer(text, reply_markup=menu_for_role("parent"))
            await state.clear()
        return

    # Mos kelmadi — ikkalasini ham bir zumga ko'rsatib, so'ng yopamiz
    await callback.message.edit_reply_markup(reply_markup=_memory_keyboard(board, revealed, matched))
    await asyncio.sleep(1.1)
    await state.update_data(revealed=[], first_pick=None, attempts=attempts)
    try:
        await callback.message.edit_reply_markup(reply_markup=_memory_keyboard(board, [], matched))
    except Exception:  # noqa: BLE001 — xabar allaqachon o'zgargan bo'lishi mumkin
        pass


# ============================================================
# KETMA-KETLIKNI ESLAB QOLISH O'YINI (SEQUENCE)
# ============================================================

def _sequence_keyboard(options, used):
    rows, row = [], []
    for i, val in enumerate(options):
        label = "▫️" if i in used else val
        row.append(InlineKeyboardButton(text=label, callback_data=f"seq_{i}"))
        if len(row) == 4:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _show_sequence_level(message, state: FSMContext, level, total_points):
    length = min(level + 2, 8)
    seq = [random.choice(SEQUENCE_EMOJIS) for _ in range(length)]

    text = f"🔢 <b>Ketma-ketlikni eslab qoling!</b>\nDaraja: {level}\n\n{'  '.join(seq)}"
    shown = await message.answer(text)
    await asyncio.sleep(min(2 + length * 0.8, 7))

    options = seq.copy()
    random.shuffle(options)
    await state.set_state(GameStates.sequence_answering)
    await state.update_data(
        sequence=seq, options=options, used=[], answer=[],
        level=level, total_points=total_points,
    )
    try:
        await shown.edit_text(
            f"🔢 Endi to'g'ri tartibda bosing! (Daraja {level})",
            reply_markup=_sequence_keyboard(options, []),
        )
    except Exception:  # noqa: BLE001
        await message.answer(
            f"🔢 Endi to'g'ri tartibda bosing! (Daraja {level})",
            reply_markup=_sequence_keyboard(options, []),
        )


@router.callback_query(F.data == "game_start_sequence")
async def start_sequence(callback: CallbackQuery, state: FSMContext):
    user = await get_parent(callback.from_user.id)
    if not user:
        await callback.answer(ACCESS_DENIED, show_alert=True)
        return
    await state.clear()
    await callback.answer()
    await _show_sequence_level(callback.message, state, level=1, total_points=0)


@router.callback_query(GameStates.sequence_answering, F.data.startswith("seq_"))
async def sequence_pick(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    seq, options = data["sequence"], data["options"]
    used, answer = data["used"], data["answer"]
    level, total_points = data["level"], data["total_points"]

    idx = int(callback.data.split("_")[1])
    if idx in used:
        await callback.answer()
        return

    used = used + [idx]
    answer = answer + [options[idx]]
    position = len(answer) - 1
    await callback.answer()

    if answer[position] != seq[position]:
        user = await get_parent(callback.from_user.id)
        stats, new_percent, changed = await save_result(user, "sequence", total_points)
        text = (
            f"❌ Noto'g'ri tartib! O'yin tugadi.\nErishilgan daraja: {level}\n"
            f"+{total_points} ball!\nJami ballaringiz: {stats.total_points}"
        )
        if changed:
            text += f"\n💸 Yangi chegirmangiz: {new_percent}%!"
        await callback.message.edit_text(text)
        await callback.message.answer("Davom etamizmi? Yana urinib ko'ring!", reply_markup=menu_for_role("parent"))
        await state.clear()
        return

    await state.update_data(used=used, answer=answer)
    await callback.message.edit_reply_markup(reply_markup=_sequence_keyboard(options, used))

    if len(answer) < len(seq):
        return

    # Daraja to'liq to'g'ri bajarildi
    level_points = level * 10
    total_points += level_points
    next_level = level + 1

    if next_level > SEQUENCE_MAX_LEVEL:
        user = await get_parent(callback.from_user.id)
        stats, new_percent, changed = await save_result(user, "sequence", total_points)
        text = f"🏆 Barcha darajalarni yakunladingiz!\n+{total_points} ball!\nJami ballaringiz: {stats.total_points}"
        if changed:
            text += f"\n💸 Yangi chegirmangiz: {new_percent}%!"
        await callback.message.edit_text(text)
        await callback.message.answer("Ajoyib natija! 🎉", reply_markup=menu_for_role("parent"))
        await state.clear()
        return

    await callback.message.edit_text(f"✅ To'g'ri! {level}-daraja bajarildi. Keyingi darajaga o'tyapmiz...")
    await asyncio.sleep(1.2)
    await _show_sequence_level(callback.message, state, next_level, total_points)


# ============================================================
# BALLAR VA CHEGIRMA
# ============================================================

@router.message(F.text == "🏆 Ballarim")
async def my_points(message: Message):
    user = await get_parent(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return

    stats, leaderboard = await get_stats_and_leaderboard(user)
    text = (
        f"🏆 <b>Ballaringiz</b>\nJami ball: {stats.total_points}\n"
        f"O'yinlar soni: {stats.games_played}\nEng yuqori natija: {stats.best_score}\n"
    )
    if leaderboard:
        text += "\n📅 Shu oy TOP ota-onalar:\n"
        for i, row in enumerate(leaderboard, start=1):
            name = row["parent__first_name"] or row["parent__username"]
            text += f"{i}. {name} — {row['month_points']} ball\n"
    await message.answer(text)


@router.message(F.text == "💸 Chegirmam")
async def my_discount(message: Message):
    user = await get_parent(message.from_user.id)
    if not user:
        await message.answer(ACCESS_DENIED)
        return

    stats, history = await get_discount_info(user)
    percent = stats.discount_percent
    text = f"💸 <b>Joriy chegirmangiz: {percent}%</b>\nJami ball: {stats.total_points}\n"

    thresholds = [(100, 5), (200, 10), (300, 15)]
    for pts, pct in thresholds:
        if pct > percent:
            text += f"\nKeyingi bosqich: {pct}% (yana {pts - stats.total_points} ball kerak)"
            break
    else:
        text += "\nSiz maksimal (15%) chegirmadasiz! 🎉"

    if history:
        text += "\n\n📜 Chegirmalar tarixi:\n"
        for h in history:
            text += f"— {h.percent}% ({h.created_at.strftime('%d.%m.%Y')})\n"

    await message.answer(text)
