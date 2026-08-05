"""User account service."""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.core.security import hash_password, verify_password
from videoforge.db.models.user import User
from videoforge.schemas.user import UserCreate, UserUpdate

logger = logging.getLogger(__name__)


class UserService:
    @staticmethod
    async def create(session: AsyncSession, data: UserCreate) -> User:
        """Create a new user; raises ValueError on duplicates."""
        existing = await session.execute(
            select(User).where(
                (User.email == data.email) | (User.username == data.username)
            )
        )
        if existing.scalar_one_or_none() is not None:
            raise ValueError("Email or username already registered")

        user = User(
            email=data.email,
            username=data.username,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            is_active=True,
            is_admin=False,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user

    @staticmethod
    async def update(
        session: AsyncSession, user: User, data: UserUpdate
    ) -> User:
        if data.full_name is not None:
            user.full_name = data.full_name
        if data.email is not None:
            user.email = data.email
        await session.commit()
        await session.refresh(user)
        return user

    @staticmethod
    async def change_password(
        session: AsyncSession, user: User, old_password: str, new_password: str
    ) -> None:
        """Change a user's password after verifying the old one."""
        if not verify_password(old_password, user.hashed_password):
            raise ValueError("Old password is incorrect")
        user.hashed_password = hash_password(new_password)
        await session.commit()

    @staticmethod
    async def list_users(
        session: AsyncSession, skip: int = 0, limit: int = 50
    ) -> list[User]:
        result = await session.execute(
            select(User).order_by(User.id).offset(skip).limit(limit)
        )
        return list(result.scalars().all())


__all__ = ["UserService"]
