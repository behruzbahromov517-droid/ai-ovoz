# AI Tabrik Bot

Professional aiogram 3 Telegram bot: matn, ovoz, rasm va lokal FFmpeg video tabriklar.

## 1. Talablar

- Python 3.12+
- Telegram bot token
- Docker va Docker Compose (tavsiya)
- AI uchun OpenAI API kaliti **yoki** mahalliy Ollama
- FFmpeg (Docker ichida o‘rnatiladi)

## 2. Tez ishga tushirish

### Docker

```bash
cp .env.example .env
# .env ichiga BOT_TOKEN va ADMIN_IDS yozing
docker compose up --build -d
```

Bot endi Telegram-da ishlaydi.

### Windows / Python

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
python -m bot.main
```

## 3. Muhim konfiguratsiya

BOT_TOKEN — @BotFather dan olingan token.

ADMIN_IDS — vergul bilan ajratilgan Telegram ID lar.

OPENAI_API_KEY — matn yaratish uchun OpenAI yoki OpenAI-compatible API kaliti.

OPENAI_BASE_URL va AI_MODEL — boshqa OpenAI-compatible servis uchun.

Kalitsiz AI: Ollama o‘rnatib, quyidagini ishga tushiring:

```bash
ollama serve
ollama pull qwen2.5:7b
```

AI kaliti va Ollama bo‘lmasa bot tushunarli xato beradi; soxta natija yaratmaydi.

## 4. Media xizmatlari

- Ovoz: Microsoft Edge neural ovozlari orqali onlayn ishlaydi (`edge-tts`).
- Rasm: lokal premium gradient karta. Optional `IMAGE_API_*` HTTP JSON API dan fon rasmini oladi.
- Video: Pillow karta + edge-tts ovoz + FFmpeg. Optional video API maydonlari `.env` uchun mo‘ljallangan.

## 5. Buyruqlar

- `/start` — bosh menyu
- `/cancel` — joriy jarayonni bekor qilish
- `/admin` — statistika (faqat admin)

## 6. Arxitektura

`bot/handlers` Telegram oqimi, `bot/services` AI/media, `bot/database` PostgreSQL/SQLite va SQLAlchemy, `bot/admin` admin panel.

## 7. Xavfsizlik

`.env` faylini commit qilmang. PostgreSQL va Redis Docker ichida ishlaydi. Barcha foydalanuvchi matnlari SQLAlchemy parametrli so‘rovlar bilan saqlanadi.
