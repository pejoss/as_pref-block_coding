"""Асинхронные операции с БД."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Log, User


async def get_user_by_login(db: AsyncSession, login: str) -> User | None:
    result = await db.execute(select(User).where(User.login == login))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    login: str,
    password_hash: str,
    role: str = "user",
) -> User:
    user = User(login=login, password_hash=password_hash, role=role)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user
