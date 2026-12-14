import os
from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, FSInputFile
from aiogram.fsm.context import FSMContext

from bot.states.text_flow import MediaFlow
from bot.keyboards.main_menu import main_menu
from bot.services.text_service import TextService
from bot.services.voice_service import VoiceService
from bot.services.image_service import ImageService
from bot.services.video_service import VideoService

router = Router()
text_service = TextService()
voice_service = VoiceService()
image_service = ImageService()
video_service = VideoService()


@router.callback_query(F.data.in_({"mode:voice", "mode:image", "mode:video"}))
async def media_start(callback: CallbackQuery, state: FSMContext) -> None:
    mode = callback.data.split(":", 1)[1]
    await state.clear()
    await state.update_data(media_mode=mode)
    await state.set_state(MediaFlow.details)
    await callback.message.edit_text("Tabrik uchun qisqacha ma’lumot bering: kimga, ismi, nimalar, til va uslub.")
    await callback.answer()


@router.message(MediaFlow.details)
async def media_generate(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    mode = data["media_mode"]
    await message.answer("✨ AI tabrik tayyorlamoqda...")
    try:
        text = await text_service.generate(recipient="aniqlash uchun ma’lumot", name="", relation=message.text, sender="foydalanuvchi", style="Samimiy", length="medium", language="O‘zbekcha")
        os.makedirs("data", exist_ok=True)
        if mode == "voice":
            path = f"data/voice_{message.from_user.id}.mp3"
            await voice_service.synthesize(text, output_path=path)
            await message.answer_voice(FSInputFile(path), caption=text)
        elif mode == "image":
            path = f"data/card_{message.from_user.id}.png"
            await image_service.create_card(text, "", "premium", path)
            await message.answer_photo(FSInputFile(path), caption=text)
        else:
            image_path = f"data/card_{message.from_user.id}.png"
            voice_path = f"data/voice_{message.from_user.id}.mp3"
            await image_service.create_card(text, "", "festival", image_path)
            await voice_service.synthesize(text, output_path=voice_path)
            video_path = f"data/video_{message.from_user.id}.mp4"
            await video_service.create_slideshow(image_path, voice_path, video_path, 12)
            await message.answer_video(FSInputFile(video_path), caption=text)
        await state.clear()
    except Exception as exc:
        await message.answer(f"Xizmatni bajarib bo‘lmadi: {exc}", reply_markup=main_menu())
