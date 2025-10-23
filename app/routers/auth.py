from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas import RegisterRequest, LoginResponse
from ..security import hash_password, verify_password, get_current_user

router = APIRouter(prefix="", tags=["auth"])

@router.post("/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.user_name == payload.user_name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="user_name already exists")
    user = User(user_name=payload.user_name, password=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "user_name": user.user_name}

@router.post("/login", response_model=LoginResponse)
def login(user = Depends(get_current_user)):
    return LoginResponse(authenticated=True, user_name=user.user_name)
