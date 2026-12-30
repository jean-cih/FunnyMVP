from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..security import get_current_user

router = APIRouter(tags=["Счётчик"])


@router.get("/count")
def get_count(user: User = Depends(get_current_user)):
    return {"count": user.count, "username": user.username}


@router.post("/increment")
def increment(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.count += 1
    db.commit()
    return {"count": user.count}


@router.post("/decrement")
def decrement(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.count -= 1
    db.commit()
    return {"count": user.count}


@router.post("/reset")
def reset(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.count = 0
    db.commit()
    return {"count": user.count}


@router.post("/congratulate")
def congratulate(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.count += 10000
    db.commit()
    return {"count": user.count}
