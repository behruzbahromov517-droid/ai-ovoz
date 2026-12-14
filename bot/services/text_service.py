from bot.services.ai_service import AIService


class TextService:
    def __init__(self) -> None:
        self.ai = AIService()

    async def generate(self, *, recipient: str, name: str, relation: str, sender: str, style: str, length: str, language: str) -> str:
        length_hint = {"short": "3-5 gap", "medium": "1 xatboshidagi 6-10 gap", "long": "2-3 xatboshili batafsil matn"}.get(length, "o‘rtacha matn")
        prompt = (
            f"{language} tilida tabrik yoz. Kimga: {recipient}. Ismi: {name}. "
            f"Munosabat: {relation}. Kimning nomidan: {sender}. Uslub: {style}. "
            f"Hajm: {length_hint}. Matn original, samimiy, takrorlanmas va mazmunli bo‘lsin. "
            "Faqat tayyor tabrikni yoz, qo‘shimcha izoh yoki sarlavha qo‘yma."
        )
        return await self.ai.generate_text(prompt)
