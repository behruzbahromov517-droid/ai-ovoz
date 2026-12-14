from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.states.text_flow import TextGreeting
from bot.keyboards.main_menu import choices, action_menu
from bot.services.text_service import TextService
from bot.database.repositories.user_repo import get_or_create_user, save_content

router = Router()
text_service = TextService()


@router.callback_query(F.data == "mode:text")
async def begin(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text("Kimsiz tabriklamoqdasiz? Masalan: do‘st, ona, ustoz.")
    await callback.answer()
    await state.set_state(TextGreeting.recipient)


@router.message(TextGreeting.recipient)
async def recipient(message: Message, state: FSMContext) -> None:
    await state.update_data(recipient=message.text.strip())
    await state.set_state(TextGreeting.name)
    await message.answer("Tabrikka kimning ismi yozilsin?")


@router.message(TextGreeting.name)
async def name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip())
    await state.set_state(TextGreeting.relation)
    await message.answer("Tabrik kim bilan qanday munosabatda? Masalan: yaqin do‘st, o‘g‘il, hamkasb.")


@router.message(TextGreeting.relation)
async def relation(message: Message, state: FSMContext) -> None:
    await state.update_data(relation=message.text.strip())
    await state.set_state(TextGreeting.sender)
    await message.answer("Bu tabrik kim nomidan yozilsin?")


@router.message(TextGreeting.sender)
async def sender(message: Message, state: FSMContext) -> None:
    await state.update_data(sender=message.text.strip())
    await state.set_state(TextGreeting.style)
    await message.answer("Uslubni tanlang:", reply_markup=choices(["Samimiy", "Romantik", "Hazilomuz", "Rasmiy", "Ta’sirli", "She’riy", "Diniy", "Zamonaviy", "Oilaviy", "Do‘stona"], "style"))


@router.callback_query(TextGreeting.style, F.data.startswith("style:"))
async def style(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(style=callback.data.split(":", 1)[1])
    await state.set_state(TextGreeting.length)
    await callback.message.edit_text("Tabrik uzunligini tanlang:", reply_markup=choices(["Qisqa", "O‘rtacha", "Uzun"], "length"))
    await callback.answer()


@router.callback_query(TextGreeting.length, F.data.startswith("length:"))
async def length(callback: CallbackQuery, state: FSMContext) -> None:
    value = callback.data.split(":", 1)[1]
    await state.update_data(length={"Qisqa": "short", "O‘rtacha": "medium", "Uzun": "long"}[value])
    await state.set_state(TextGreeting.language)
    await callback.message.edit_text("Tilni tanlang:", reply_markup=choices(["O‘zbekcha", "Русский", "English"], "lang"))
    await callback.answer()


@router.callback_query(TextGreeting.language, F.data.startswith("lang:"))
async def language(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    lang_name = callback.data.split(":", 1)[1]
    lang_code = {"O‘zbekcha": "uz", "Русский": "ru", "English": "en"}[lang_name]
    await state.update_data(language=lang_name)
    data = await state.get_data()
    await callback.message.edit_text("✨ Tabrik yozilmoqda…")
    try:
        result = await text_service.generate(recipient=data["recipient"], name=data["name"], relation=data["relation"], sender=data["sender"], style=data["style"], length=data["length"], language=lang_name)
        user = await get_or_create_user(session, callback.from_user.id, callback.from_user.full_name, callback.from_user.username)
        item = await save_content(session, user, "text", result)
        await callback.message.edit_text(f"<b>Yangi tabrik:</b>\n\n{result}", reply_markup=action_menu(item.id), parse_mode="HTML")
        await state.update_data(last_text=result, language_code=lang_code)
    except Exception as exc:
        await callback.message.edit_text(f"{exc}", reply_markup=action_menu())
    await callback.answer()
