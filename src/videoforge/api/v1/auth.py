"""Authentication endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.api.deps import CurrentUser
from videoforge.core.security import create_access_token
from videoforge.db.models.user import User
from videoforge.db.session import get_db
from videoforge.schemas.auth import PasswordChange, RegisterRequest, Token
from videoforge.schemas.common import Message
from videoforge.schemas.user import UserCreate, UserRead
from videoforge.services.auth_service import AuthService
from videoforge.services.user_service import UserService

router = APIRouter()


@router.post("/login", response_model=Token, summary="Login (OAuth2 password flow)")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_db),
) -> Token:
    user = await AuthService.authenticate(session, form_data.username, form_data.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(user.id, {"username": user.username})
    return Token(access_token=token, expires_in=3600)


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(
    data: RegisterRequest, session: AsyncSession = Depends(get_db)
) -> UserRead:
    try:
        user = await UserService.create(session, UserCreate(**data.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return UserRead.model_validate(user)


@router.post("/change-password", response_model=Message)
async def change_password(
    data: PasswordChange,
    current_user: CurrentUser,
    session: AsyncSession = Depends(get_db),
) -> Message:
    try:
        await UserService.change_password(
            session, current_user, data.old_password, data.new_password
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return Message(detail="Password updated successfully")
