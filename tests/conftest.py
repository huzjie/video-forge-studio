"""Pytest fixtures."""
from __future__ import annotations

import asyncio
import os
import sys
import tempfile
from pathlib import Path

import pytest
import pytest_asyncio

# Ensure src is importable regardless of cwd
SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

# Use a file-based SQLite DB so background asyncio tasks (which open their own
# connections) share the same database. `:memory:` would isolate per-connection.
_TMP_DB = tempfile.mktemp(suffix="_videoforge_test.db")

os.environ.setdefault("VIDEOFORGE_SECRET_KEY", "test-secret-key")
os.environ.setdefault("VIDEOFORGE_ENV", "test")
os.environ.setdefault("VIDEOFORGE_DB_URL", f"sqlite+aiosqlite:///{_TMP_DB}")
os.environ.setdefault("VIDEOFORGE_ENGINES", "mock")


@pytest.fixture(autouse=True)
def _clear_settings_cache():
    """Drop the cached settings between tests so env overrides take effect."""
    from videoforge.config.settings import clear_settings_cache

    clear_settings_cache()
    yield
    clear_settings_cache()


@pytest.fixture(scope="session")
def event_loop():
    """Create a session-scoped event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session():
    """Provide an isolated in-memory async DB session with tables created."""
    from videoforge.db import models  # noqa: F401 - register models
    from videoforge.db.base import Base
    from videoforge.db.session import SessionLocal, engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with SessionLocal() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def client():
    """FastAPI TestClient wrapping the app (httpx AsyncClient).

    Creates all tables on the app's engine before serving requests, and
    drops them afterwards so each test starts with a clean database.
    """
    from videoforge.db import models as _  # noqa: F401 - register models
    from videoforge.db.base import Base
    from videoforge.db.session import engine
    from httpx import ASGITransport, AsyncClient

    from videoforge.main import app

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
