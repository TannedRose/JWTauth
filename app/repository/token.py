import hashlib
from datetime import datetime, timezone

from sqlalchemy import select, update

from app.db.models import RefreshToken
from app.db.session import LocalSession


async def save_refresh_token(user_id: int, token: str, expires_at: datetime) -> int:
    async with LocalSession() as session:
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        token = (
            RefreshToken(
                user_id=user_id,
                token_hash=token_hash,
                expires_at=expires_at,
            )
        )
        session.add(token)
        await session.commit()
        await session.refresh(token)
        return token.id


async def verify_refresh_token(token: str) -> int | None:
    async with LocalSession() as session:
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        token = (
            select(RefreshToken)
            .where(RefreshToken.token_hash == token_hash,
                   RefreshToken.revoked == False)
            .limit(1)
        )
        result = await session.execute(token)
        token = result.scalar_one_or_none()
        if token is None or token.expires_at < datetime.now(timezone.utc):
            return None
        token.revoked = True
        user_id = token.user_id
        await session.commit()

        return user_id


async def logout(token: str):
    async with LocalSession() as session:
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        token = (
            select(RefreshToken)
            .where(RefreshToken.token_hash == token_hash)
        )
        result = await session.execute(token)
        token = result.scalar_one_or_none()
        if token is None or token.expires_at < datetime.now(timezone.utc):
            return None
        token.revoked = True
        await session.commit()

        return token


async def logout_all(user_id: int):
    async with LocalSession() as session:
        await session.execute(
            update(RefreshToken)
            .where(
                RefreshToken.user_id == user_id,
                RefreshToken.revoked == False
            )
            .values(revoked=True)
        )
        await session.commit()

