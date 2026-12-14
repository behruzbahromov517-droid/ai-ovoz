from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.models import User, Content


async def get_or_create_user(session: AsyncSession, telegram_id: int, full_name: str, username: str | None) -> User:
    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(telegram_id=telegram_id, full_name=full_name, username=username)
        session.add(user)
        await session.commit()
    elif user.full_name != full_name or user.username != username:
        user.full_name, user.username = full_name, username
        await session.commit()
    return user


async def save_content(session: AsyncSession, user: User, kind: str, text: str, file_path: str | None = None, title: str = "Tabrik") -> Content:
    item = Content(user_id=user.id, kind=kind, text=text, file_path=file_path, title=title)
    session.add(item)
    await session.commit()
    return item


async def list_content(session: AsyncSession, user: User, favorites: bool = False, limit: int = 20) -> list[Content]:
    query = select(Content).where(Content.user_id == user.id).order_by(Content.created_at.desc()).limit(limit)
    if favorites:
        query = query.where(Content.is_favorite.is_(True))
    result = await session.execute(query)
    return list(result.scalars())


async def toggle_favorite(session: AsyncSession, content_id: int, user: User) -> bool:
    result = await session.execute(select(Content).where(Content.id == content_id, Content.user_id == user.id))
    item = result.scalar_one_or_none()
    if item is None:
        return False
    item.is_favorite = not item.is_favorite
    await session.commit()
    return item.is_favorite


async def admin_stats(session: AsyncSession) -> dict:
    users = await session.scalar(select(func.count(User.id)))
    contents = await session.scalar(select(func.count(Content.id)))
    by_kind = {}
    for kind in ("text", "voice", "image", "video"):
        by_kind[kind] = await session.scalar(select(func.count(Content.id)).where(Content.kind == kind)) or 0
    return {"users": users or 0, "contents": contents or 0, **by_kind}
