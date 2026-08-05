"""Async database session management.

Uses SQLAlchemy 2.0 async engine. For SQLite we use aiosqlite under the hood;
for PostgreSQL, psycopg2 via the async driver variant ``postgresql+psycopg2``
is replaced by ``postgresql+asyncpg`` at runtime when detected.
"""
from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from videoforge.config.settings import get_settings

settings = get_settings()


def _async_dsn(dsn: str) -> str:
    """Convert a sync DSN to an async-compatible one."""
    if dsn.startswith("postgresql+psycopg2://"):
        return dsn.replace("postgresql+psycopg2://", "postgresql+asyncpg://", 1)
    if dsn.startswith("postgresql://"):
        return dsn.replace("postgresql://", "postgresql+asyncpg://", 1)
    if dsn.startswith("sqlite:///"):
        return dsn.replace("sqlite:///", "sqlite+aiosqlite:///", 1)
    return dsn


engine = create_async_engine(
    _async_dsn(settings.database_url),
    echo=settings.debug,
    pool_pre_ping=True,
)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency that yields an async DB session."""
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


__all__ = ["engine", "SessionLocal", "get_db"]
