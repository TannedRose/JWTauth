from fastapi import APIRouter, Depends

from app.schemas.auth import LoginSchema, TokensAnswerSchema, RefreshRequestSchema
from app.services.auth import registration, login, refresh, logout_user, logout_users, get_me
from app.validators.auth import get_current_user

router = APIRouter()

@router.post("/auth/register")
async def register(data: LoginSchema) -> TokensAnswerSchema:
    """Регистрация пользователя"""
    return await registration(data)

@router.post("/auth/login")
async def login_user(data: LoginSchema) -> TokensAnswerSchema:
    """Вход пользователя в УЗ"""
    return await login(data)

@router.post("/auth/refresh")
async def refresh_token(data: RefreshRequestSchema) -> TokensAnswerSchema:
    """Получение access токена"""
    return await refresh(data)

@router.post("/auth/logout")
async def logout(data: RefreshRequestSchema):
    """Выход из аккаунта на конкретном устройстве"""
    return await logout_user(data)


@router.post("/auth/logout/all")
async def logout_all_users(data: RefreshRequestSchema):
    """Выход из аккаунта на всех устройствах"""
    return await logout_users(data)

@router.get("/auth/user")
async def get_user(current_user: dict = Depends(get_current_user)):
    return await get_me(current_user)