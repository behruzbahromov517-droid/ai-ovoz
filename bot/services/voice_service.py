import edge_tts


VOICE_MAP = {
    ("uz", "female"): "uz-UZ-MadinaNeural",
    ("uz", "male"): "uz-UZ-SardorNeural",
    ("ru", "female"): "ru-RU-SvetlanaNeural",
    ("ru", "male"): "ru-RU-DmitryNeural",
    ("en", "female"): "en-US-AriaNeural",
    ("en", "male"): "en-US-GuyNeural",
}


class VoiceService:
    async def synthesize(self, text: str, language: str = "uz", gender: str = "female", rate: str = "+0%", output_path: str = "voice.mp3") -> str:
        voice = VOICE_MAP.get((language, gender), "uz-UZ-MadinaNeural")
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
        await communicate.save(output_path)
        return output_path
