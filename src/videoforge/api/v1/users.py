"""User endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.api.deps import CurrentAdmin, CurrentUser, DbSession, PageParams
from videoforge.db.models.user import User
from videoforge.schemas.common import Message, Page, paginate
from videoforge.schemas.user import UserRead, UserUpdate
from videoforge.services.user_service import UserService

router = APIRouter()


@router.get("/me", response_model=UserRead, summary="Current user profile")
async def get_me(current_user: CurrentUser) -> UserRead:
    return UserRead.model_validate(current_user)


@router.put("/me", response_model=UserRead, summary="Update current user")
async def update_me(
    data: UserUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> UserRead:
    updated = await UserService.update(session, current_user, data)
    return UserRead.model_validate(updated)


@router.get("", response_model=Page[UserRead], summary="List users (admin)")
async def list_users(
    session: DbSession,
    params: PageParams,
    _: CurrentAdmin,
) -> Page[UserRead]:
    page, page_size = params
    stmt = select(User).order_by(User.id)
    from videoforge.core.pagination import paginate_query

    result = await paginate_query(session, stmt, page, page_size)
    items = [UserRead.model_validate(u) for u in result.items]
    return Page(items=items, total=result.total, page=page, page_size=page_size, pages=result.pages)


@router.get("/{user_id}", response_model=UserRead, summary="Get user (admin)")
async def get_user(
    user_id: int,
    session: DbSession,
    _: CurrentAdmin,
) -> UserRead:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserRead.model_validate(user)


@router.delete("/{user_id}", response_model=Message, summary="Deactivate user (admin)")
async def deactivate_user(
    user_id: int,
    session: DbSession,
    _: CurrentAdmin,
) -> Message:
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.is_admin:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate admin")
    user.is_active = False
    await session.commit()
    return Message(detail="User deactivated")
