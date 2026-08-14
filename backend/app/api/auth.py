from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import (
    UserCreate, UserLogin, UserResponse, TokenResponse, UserUpdate,
)
from app.services.auth_service import (
    create_user, authenticate_user, create_access_token, get_current_user,
)

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    user = create_user(db, payload.username, payload.email, payload.password)
    token = create_access_token({"sub": user.id})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Login and receive a JWT token."""
    user = authenticate_user(db, username=payload.username, email=payload.email, password=payload.password)
    token = create_access_token({"sub": user.id})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/profile", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    """Get the current user's profile."""
    return UserResponse.model_validate(current_user)


@router.put("/profile", response_model=UserResponse)
def update_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update the current user's profile."""
    if payload.username is not None:
        existing = db.query(User).filter(
            User.username == payload.username, User.id != current_user.id
        ).first()
        if existing:
            raise HTTPException(status_code=409, detail="用户名已存在")
        current_user.username = payload.username
    if payload.email is not None:
        existing = db.query(User).filter(
            User.email == payload.email, User.id != current_user.id
        ).first()
        if existing:
            raise HTTPException(status_code=409, detail="邮箱已存在")
        current_user.email = payload.email
    if payload.avatar is not None:
        current_user.avatar = payload.avatar

    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)
