import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from ..config import ALGORITHM, SECRET_KEY
from ..database import get_db
from ..models import User
from ..schemas import UserAuth
from ..security import (
    create_tokens,
    hash_password,
    hash_token,
    limiter,
    set_refresh_cookie,
    verify_password,
)

router = APIRouter(tags=["Авторизация"])


@router.post("/register")
@limiter.limit("3/minute")
def register(
    request: Request, response: Response, data: UserAuth, db: Session = Depends(get_db)
):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Такой логин уже есть")

    access_token, refresh_token = create_tokens(data.username)
    new_user = User(
        username=data.username,
        hashed_password=hash_password(data.password),
        count=0,
        refresh_token_hash=hash_token(refresh_token),
    )
    db.add(new_user)
    db.commit()

    set_refresh_cookie(response, refresh_token)
    return {"token": access_token}


@router.post("/login")
@limiter.limit("5/minute")
def login(
    request: Request, response: Response, data: UserAuth, db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Неверный логин или пароль")

    access_token, refresh_token = create_tokens(data.username)
    user.refresh_token_hash = hash_token(refresh_token)
    db.commit()

    set_refresh_cookie(response, refresh_token)
    return {"token": access_token}


@router.post("/refresh")
def refresh(
    response: Response, refresh_token: str = Cookie(None), db: Session = Depends(get_db)
):
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Нет refresh-токена")

    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Неверный тип токена")
        username = payload.get("sub")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Refresh-токен истёк")

    user = db.query(User).filter(User.username == username).first()
    if not user or user.refresh_token_hash != hash_token(refresh_token):
        raise HTTPException(status_code=401, detail="Токен отозван")

    new_access, new_refresh = create_tokens(user.username)
    user.refresh_token_hash = hash_token(new_refresh)
    db.commit()

    set_refresh_cookie(response, new_refresh)
    return {"token": new_access}


@router.post("/logout")
def logout(
    response: Response, refresh_token: str = Cookie(None), db: Session = Depends(get_db)
):
    if refresh_token:
        try:
            payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
            user = db.query(User).filter(User.username == payload.get("sub")).first()
            if user:
                user.refresh_token_hash = None
                db.commit()
        except jwt.PyJWTError:
            pass
    response.delete_cookie("refresh_token")
    return {"status": "ok"}
