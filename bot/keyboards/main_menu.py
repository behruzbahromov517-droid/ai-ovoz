from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text="📝 Matnli tabrik", callback_data="mode:text"), InlineKeyboardButton(text="🎙 Ovozli tabrik", callback_data="mode:voice")],
        [InlineKeyboardButton(text="🖼 Rasmli tabrik", callback_data="mode:image"), InlineKeyboardButton(text="🎬 Video tabrik", callback_data="mode:video")],
        [InlineKeyboardButton(text="❤️ Sevgi izhorlari", callback_data="category:Sevgi izhorlari"), InlineKeyboardButton(text="🎂 Tug‘ilgan kun", callback_data="category:Tug‘ilgan kun")],
        [InlineKeyboardButton(text="💍 To‘y va nikoh", callback_data="category:To‘y va nikoh"), InlineKeyboardButton(text="🎓 Bitiruv", callback_data="category:Bitiruv")],
        [InlineKeyboardButton(text="🌙 Bayramlar", callback_data="category:Bayramlar"), InlineKeyboardButton(text="👨‍👩‍👧 Oila", callback_data="category:Oila")],
        [InlineKeyboardButton(text="📚 Kategoriyalar", callback_data="categories"), InlineKeyboardButton(text="⭐ Sevimlilar", callback_data="favorites")],
        [InlineKeyboardButton(text="📜 Tarix", callback_data="history"), InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="settings")],
        [InlineKeyboardButton(text="👨‍💻 Yordam", callback_data="help")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def action_menu(content_id: int | None = None) -> InlineKeyboardMarkup:
    suffix = f":{content_id}" if content_id else ""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Yangi", callback_data="action:regen"), InlineKeyboardButton(text="✏️ Tahrirlash", callback_data="action:edit")],
        [InlineKeyboardButton(text="⭐ Saqlash", callback_data=f"save{suffix}"), InlineKeyboardButton(text="🎙 Ovozga aylantirish", callback_data="action:voice")],
        [InlineKeyboardButton(text="🖼 Rasmga aylantirish", callback_data="action:image")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="main")],
    ])


def choices(items: list[str], prefix: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=item, callback_data=f"{prefix}:{item}")] for item in items])


def back_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="main")]])


def categories_menu() -> InlineKeyboardMarkup:
    groups = ["Tug‘ilgan kun", "To‘y va nikoh", "Oila", "Bayramlar", "Ta’lim va ish", "Sevgi izhorlari", "Do‘stlik", "Minnatdorchilik", "Yubiley", "Maxsus sanalar"]
    return choices(groups, "category")
