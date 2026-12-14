from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from bot.config import settings
from bot.database.repositories.user_repo import admin_stats
from bot.database.models import User

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_id_set


@router.message(Command("admin"))
async def admin(message: Message, session: AsyncSession) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("Ruxsat yo‘q.")
        return
    stats = await admin_stats(session)
    await message.answer(
        "<b>Admin panel</b>\n"
        f"Foydalanuvchilar: {stats['users']}\n"
        f"Jami kontent: {stats['contents']}\n"
        f"Matn: {stats['text']} | Ovoz: {stats['voice']}\n"
        f"Rasm: {stats['image']} | Video: {stats['video']}",
        parse_mode="HTML",
    )


@router.message(Command("broadcast"))
async def broadcast(message: Message, session: AsyncSession) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("Ruxsat yo‘q.")
        return
    text = message.text.partition(" ")[2].strip()
    if not text:
        await message.answer("Format: /broadcast <xabar matni>")
        return
    result = await session.execute(select(User.telegram_id).where(User.is_blocked.is_(False)))
    ids = list(result.scalars())
    sent = 0
    for telegram_id in ids:
        try:
            await message.bot.send_message(telegram_id, text)
            sent += 1
        except Exception:
            continue
    await message.answer(f"Ommaviy xabar yuborildi: {sent}/{len(ids)}")
