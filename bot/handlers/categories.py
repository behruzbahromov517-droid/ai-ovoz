from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from bot.states.text_flow import TextGreeting, MediaFlow
from bot.keyboards.main_menu import categories_menu, choices

router = Router()


@router.callback_query(F.data == "categories")
async def all_categories(callback: CallbackQuery) -> None:
    await callback.message.edit_text("Barcha kategoriyalar:", reply_markup=categories_menu())
    await callback.answer()


@router.callback_query(F.data.startswith("category:"))
async def category(callback: CallbackQuery, state: FSMContext) -> None:
    category_name = callback.data.split(":", 1)[1]
    await state.clear()
    await state.update_data(recipient=category_name)
    await callback.message.edit_text(
        f"📚 <b>{category_name}</b> tanlandi. Tabrik turini tanlang:",
        reply_markup=choices(["Matnli", "Ovozli", "Rasmli", "Video"], "catmode"),
        parse_mode="HTML",
    )
    await callback.answer()


@router.callback_query(F.data.startswith("catmode:"))
async def category_mode(callback: CallbackQuery, state: FSMContext) -> None:
    mode_name = callback.data.split(":", 1)[1]
    if mode_name == "Matnli":
        await state.set_state(TextGreeting.name)
        await callback.message.edit_text("Tabrikka kimning ismi yozilsin?")
    else:
        mode = {"Ovozli": "voice", "Rasmli": "image", "Video": "video"}[mode_name]
        await state.update_data(media_mode=mode)
        await state.set_state(MediaFlow.details)
        await callback.message.edit_text("Kimga, ismi, munosabat va til kabi qisqa ma’lumotlarni yozing.")
    await callback.answer()
