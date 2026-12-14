from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories.user_repo import get_or_create_user
from bot.keyboards.main_menu import main_menu

router = Router()


@router.message(CommandStart())
async def start(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    await get_or_create_user(session, message.from_user.id, message.from_user.full_name, message.from_user.username)
    await message.answer(
        "👋 Assalomu alaykum!\n\nMen <b>AI Tabrik Bot</b>man — matn, ovoz, rasm va video tabriklar yarataman. Kerakli xizmatni tanlang.",
        reply_markup=main_menu(), parse_mode="HTML",
    )


@router.callback_query(F.data == "main")
async def main_back(callback: CallbackQuery, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("🏠 <b>Bosh menyu</b>", reply_markup=main_menu(), parse_mode="HTML")
    await callback.answer()


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Jarayon bekor qilindi.", reply_markup=main_menu())
