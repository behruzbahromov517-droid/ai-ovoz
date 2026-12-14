import os
from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.repositories.user_repo import get_or_create_user, save_content, toggle_favorite, list_content
from bot.keyboards.main_menu import main_menu
from bot.services.voice_service import VoiceService
from bot.services.image_service import ImageService
from bot.states.text_flow import TextGreeting

router = Router()
voice_service = VoiceService()
image_service = ImageService()


@router.callback_query(F.data.startswith("save:"))
async def save(callback: CallbackQuery, session: AsyncSession) -> None:
    content_id = int(callback.data.split(":", 1)[1])
    user = await get_or_create_user(session, callback.from_user.id, callback.from_user.full_name, callback.from_user.username)
    favorite = await toggle_favorite(session, content_id, user)
    await callback.answer("⭐ Sevimlilar ro‘yxatiga qo‘shildi." if favorite else "⭐ Sevimlilardan olib tashlandi.")


@router.callback_query(F.data == "favorites")
async def favorites(callback: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, callback.from_user.id, callback.from_user.full_name, callback.from_user.username)
    items = await list_content(session, user, favorites=True)
    if not items:
        await callback.message.edit_text("Sevimli tabriklar hali yo‘q.", reply_markup=main_menu())
    else:
        text = "⭐ <b>Sevimli tabriklar</b>\n\n" + "\n\n".join(f"{i+1}. {item.text[:400]}" for i, item in enumerate(items))
        await callback.message.edit_text(text, reply_markup=main_menu(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "history")
async def history(callback: CallbackQuery, session: AsyncSession) -> None:
    user = await get_or_create_user(session, callback.from_user.id, callback.from_user.full_name, callback.from_user.username)
    items = await list_content(session, user)
    if not items:
        await callback.message.edit_text("Tarix bo‘sh.", reply_markup=main_menu())
    else:
        text = "📜 <b>Oxirgi yaratgan tabriklar</b>\n\n" + "\n\n".join(f"{i+1}. [{item.kind}] {item.text[:300]}" for i, item in enumerate(items))
        await callback.message.edit_text(text, reply_markup=main_menu(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "settings")
async def settings(callback: CallbackQuery) -> None:
    await callback.message.edit_text("⚙️ Til sozlamalari: O‘zbekcha / Русский / English\nHozirda asosiy til — O‘zbekcha.", reply_markup=main_menu())
    await callback.answer()


@router.callback_query(F.data == "help")
async def help_view(callback: CallbackQuery) -> None:
    await callback.message.edit_text("Yordam:\n1. Xizmatni tanlang.\n2. Savollarga javob bering.\n3. Natijani saqlang yoki yangisini yarating.\n4. To‘xtatish: /cancel", reply_markup=main_menu())
    await callback.answer()


@router.callback_query(F.data.in_({"action:regen", "action:edit"}))
async def restart_text(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(TextGreeting.recipient)
    await callback.message.edit_text("Kimsiz tabriklamoqdasiz? Masalan: do‘st, ona, ustoz.")
    await callback.answer("Tahrirlash uchun yangi ma’lumotlar beriladi." if callback.data.endswith("edit") else "Yangi tabrik boshlangan.")


@router.callback_query(F.data == "action:voice")
async def convert_voice(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    text = data.get("last_text")
    if not text:
        await callback.answer("Avval tabrik matnini yarating.", show_alert=True)
        return
    await callback.answer("Ovoz yaratilmoqda...")
    path = f"data/voice_{callback.from_user.id}.mp3"
    os.makedirs("data", exist_ok=True)
    await voice_service.synthesize(text, data.get("language_code", "uz"), "female", output_path=path)
    user = await get_or_create_user(session, callback.from_user.id, callback.from_user.full_name, callback.from_user.username)
    await save_content(session, user, "voice", text, path)
    await callback.message.answer_voice(FSInputFile(path), caption="🎙 Sizning ovozli tabrigingiz")


@router.callback_query(F.data == "action:image")
async def convert_image(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    data = await state.get_data()
    text = data.get("last_text")
    if not text:
        await callback.answer("Avval tabrik matnini yarating.", show_alert=True)
        return
    await callback.answer("Rasm yaratilmoqda...")
    path = f"data/card_{callback.from_user.id}.png"
    os.makedirs("data", exist_ok=True)
    await image_service.create_card(text, data.get("name", ""), "premium", path)
    user = await get_or_create_user(session, callback.from_user.id, callback.from_user.full_name, callback.from_user.username)
    await save_content(session, user, "image", text, path)
    await callback.message.answer_photo(FSInputFile(path), caption="🖼 Sizning rasmli tabrigingiz")
