import hashlib
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, Header, HTTPException, Response
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from .config import SECRET_KEY, ALGORITHM
from .database import get_db
from .models import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
limiter = Limiter(key_func=get_remote_address)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_tokens(username: str) -> tuple[str, str]:
    now = datetime.now(timezone.utc)
    access_token = jwt.encode(
        {"sub": username, "type": "access", "exp": now + timedelta(minutes=15)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    refresh_token = jwt.encode(
        {"sub": username, "type": "refresh", "exp": now + timedelta(days=7)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return access_token, refresh_token


def set_refresh_cookie(response: Response, refresh_token: str) -> None:
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        samesite="lax",
        secure=False,  # В продакшене с HTTPS поменять на True
        max_age=7 * 24 * 60 * 60,
    )


def get_current_user(
    authorization: str = Header(None), db: Session = Depends(get_db)
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Не авторизован")

    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Неверный тип токена")
        username = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Неверный или просроченный токен")

    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    return user
