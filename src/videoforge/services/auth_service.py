"""Authentication & user bootstrap service."""
from __future__ import annotations

import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.config.settings import get_settings
from videoforge.core.security import hash_password, verify_password
from videoforge.db.models.user import User
from videoforge.db.session import SessionLocal

logger = logging.getLogger(__name__)


class AuthService:
    """Handles login, token verification and admin bootstrap."""

    @staticmethod
    async def authenticate(
        session: AsyncSession, username: str, password: str
    ) -> User | None:
        """Validate credentials; return user or None."""
        result = await session.execute(
            select(User).where(
                (User.username == username) | (User.email == username)
            )
        )
        user = result.scalar_one_or_none()
        if user is None or not user.is_active:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    @staticmethod
    async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
        return await session.get(User, user_id)

    @staticmethod
    async def ensure_admin() -> None:
        """Create the admin account if it does not exist (idempotent)."""
        settings = get_settings()
        async with SessionLocal() as session:
            result = await session.execute(
                select(User).where(User.email == settings.admin_email)
            )
            if result.scalar_one_or_none() is not None:
                return
            admin = User(
                email=settings.admin_email,
                username="admin",
                hashed_password=hash_password(settings.admin_password),
                full_name="System Administrator",
                is_active=True,
                is_admin=True,
            )
            session.add(admin)
            await session.commit()
            logger.info("Created admin user %s", settings.admin_email)


__all__ = ["AuthService"]
