import httpx
from openai import AsyncOpenAI
from bot.config import settings


class AIService:
    async def generate_text(self, prompt: str) -> str:
        if settings.openai_api_key:
            client = AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)
            response = await client.chat.completions.create(
                model=settings.ai_model,
                messages=[{"role": "system", "content": "Siz o‘zbek, rus va ingliz tillarida original tabriklar yozadigan professional yozuvchisiz. Har safar yangi, tabiiy va hissiyotli matn yozing."}, {"role": "user", "content": prompt}],
                temperature=0.95,
            )
            return response.choices[0].message.content.strip()

        try:
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(f"{settings.ollama_base_url.rstrip('/')}/api/generate", json={"model": settings.ollama_model, "prompt": prompt, "stream": False})
                response.raise_for_status()
                text = response.json().get("response", "").strip()
                if text:
                    return text
        except Exception:
            pass
        raise RuntimeError("AI xizmati mavjud emas. OpenAI kalitini yoki ishlayotgan Ollama serverini sozlang.")
