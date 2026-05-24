from sqlalchemy import select

from app.db.models import User
from app.db.session import LocalSession
from app.validators.auth import hash_password



async def is_user_exists(login: str) -> bool:
    async with LocalSession() as session:
        stmt = (
            select(User)
            .where(User.login == login)
            .limit(1)
        )
        result = await session.execute(stmt)
        user = result.scalar()

        return user is not None

async def add_user(data) -> User:
    async with LocalSession() as session:
        hashed_password = hash_password(data.password)
        user = (
            User(
                login=data.login,
                password_hash=hashed_password,
            )
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

        return user


async def get_user_by_id(user_id: int) -> User:
    async with LocalSession() as session:
        stmt = (
            select(User)
            .where(User.id == user_id)
        )
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        return user


async def get_user_by_login(login: str) -> User:
    async with LocalSession() as session:
        stmt = (
            select(User)
            .where(User.login == login)
        )
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        return user
