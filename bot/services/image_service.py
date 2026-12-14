import os
import base64
from io import BytesIO
import httpx
from PIL import Image, ImageDraw, ImageFont
from bot.config import settings


class ImageService:
    async def create_card(self, text: str, name: str = "", style: str = "premium", output_path: str = "greeting.png") -> str:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        if settings.image_api_base_url and settings.image_api_key:
            try:
                async with httpx.AsyncClient(timeout=90) as client:
                    payload = {
                        "model": "gpt-image-1",
                        "prompt": f"{style} greeting card background, celebration, elegant, no text, vertical square composition",
                        "size": "1024x1024",
                        "n": 1,
                    }
                    response = await client.post(settings.image_api_base_url, headers={"Authorization": f"Bearer {settings.image_api_key}"}, json=payload)
                    response.raise_for_status()
                    data = response.json()
                    item = data.get("data", [{}])[0]
                    if item.get("url"):
                        image_response = await client.get(item["url"])
                        image_response.raise_for_status()
                        base = Image.open(BytesIO(image_response.content)).convert("RGB").resize((1080, 1080))
                    elif item.get("b64_json"):
                        base = Image.open(BytesIO(base64.b64decode(item["b64_json"]))).convert("RGB").resize((1080, 1080))
                    else:
                        base = self._gradient()
            except Exception:
                base = self._gradient()
        else:
            base = self._gradient()

        overlay = Image.new("RGBA", base.size, (35, 26, 62, 175))
        base = Image.alpha_composite(base.convert("RGBA"), overlay)
        draw = ImageDraw.Draw(base)
        font_title = self._font(58, bold=True)
        font_text = self._font(40)
        if name:
            draw.text((540, 160), name, fill="white", font=font_title, anchor="mm", align="center")
        wrapped = self._wrap(text, font_text, draw, 850)
        draw.multiline_text((540, 540), wrapped, fill="white", font=font_text, anchor="mm", align="center", spacing=16)
        base.convert("RGB").save(output_path, quality=95)
        return output_path

    @staticmethod
    def _gradient() -> Image.Image:
        img = Image.new("RGB", (1080, 1080))
        pixels = img.load()
        for y in range(1080):
            for x in range(1080):
                pixels[x, y] = (int(45 + x / 1080 * 70), int(35 + y / 1080 * 55), int(100 + (x + y) / 2160 * 85))
        return img

    @staticmethod
    def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        candidates = [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
        for path in candidates:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    @staticmethod
    def _wrap(text: str, font: ImageFont.FreeTypeFont, draw: ImageDraw.ImageDraw, max_width: int) -> str:
        words = text.split()
        lines, line = [], ""
        for word in words:
            test = f"{line} {word}".strip()
            if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
                line = test
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
        return "\n".join(lines)
