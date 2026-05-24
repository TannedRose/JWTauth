from datetime import datetime, timezone, timedelta

from cryptography.hazmat.primitives.keywrap import aes_key_wrap
from jose import jwt
from fastapi import HTTPException

from app.repository.token import save_refresh_token, verify_refresh_token, logout, logout_all
from app.schemas.auth import LoginSchema, TokensAnswerSchema, RefreshRequestSchema
from app.repository.user import add_user, is_user_exists, get_user_by_id
from app.repository.user import get_user_by_login
from app.validators.auth import create_refresh_token, create_access_token, verify_password, decode_token

from settings import settings

async def registration(data: LoginSchema) -> TokensAnswerSchema:
    if await is_user_exists(data.login):
        raise HTTPException(status_code=400, detail="User already exists")

    user = await add_user(data)

    refresh_token = create_refresh_token(user.id)
    access_token = create_access_token(user.id)

    if user is not None:
        return TokensAnswerSchema(refresh_token=refresh_token, access_token=access_token)
    else:
        raise HTTPException(status_code=400, detail="Adding new user failed")


async def login(data: LoginSchema) -> TokensAnswerSchema:
    user = await get_user_by_login(data.login)
    if not user or not  verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    refresh_token = create_refresh_token(user.id)
    access_token = create_access_token(user.id)

    await save_refresh_token(user.id,
                             refresh_token,
                             datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))

    return TokensAnswerSchema(refresh_token=refresh_token, access_token=access_token)


async def refresh(data: RefreshRequestSchema) -> TokensAnswerSchema:
    if not data.refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token missing")

    payload = jwt.decode(data.refresh_token, settings.REFRESH_SECRET, algorithms=[settings.ALGORITHM], options={"verify_exp": False})

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")

    user_id = await verify_refresh_token(data.refresh_token)

    if not user_id:
        raise HTTPException(status_code=404, detail="Invalid refresh token")

    new_access_token = create_access_token(user_id)
    new_refresh_token = create_refresh_token(user_id)

    await save_refresh_token(user_id,
                             new_refresh_token,
                             datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))

    return TokensAnswerSchema(refresh_token=new_refresh_token, access_token=new_access_token)


async def logout_user(data: RefreshRequestSchema):
    token = await logout(data.refresh_token)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    return {"Logged out": True}


async def logout_users(data: RefreshRequestSchema):
    data = decode_token(data.refresh_token, "refresh")
    await logout_all(int(data.get("sub")))

    return {"Logged out all": True}

async def get_me(current_user):
    return await get_user_by_id(current_user)
