from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials

from settings import settings


ACCESS_SECRET = settings.ACCESS_SECRET
REFRESH_SECRET = settings.REFRESH_SECRET
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS



security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def create_token(data: dict, expires_delta: timedelta, token_type: str) -> str:
    if token_type == "access":
        SECRET_KEY = ACCESS_SECRET
    elif token_type == "refresh":
        SECRET_KEY = REFRESH_SECRET
    else:
        raise ValueError(f"TOKEN_TYPE must be 'access' or 'refresh', but given {token_type}")
    to_encode = data.copy()
    to_encode["exp"] = datetime.now(timezone.utc) + expires_delta
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(user_id: int) -> str:
    return create_token(
        {"sub": str(user_id), "type": "access"},
        timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        token_type = "access"
    )


def create_refresh_token(user_id: int) -> str:
    return create_token(
        {"sub": str(user_id), "type": "refresh"},
        timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        token_type = "refresh"
    )


def decode_token(token: str, token_type: str) -> dict:
    try:
        if token_type == "access":
            SECRET_KEY = ACCESS_SECRET
        elif token_type == "refresh":
            SECRET_KEY = REFRESH_SECRET
        else:
            raise ValueError(f"TOKEN_TYPE must be 'access' or 'refresh', but given {token_type}")
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалидный токен",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    data = decode_token(token, "access")
    return int(data.get("sub"))