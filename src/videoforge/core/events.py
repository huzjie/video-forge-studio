"""App lifecycle event hooks."""
from __future__ import annotations

import logging

from fastapi import FastAPI

logger = logging.getLogger(__name__)


async def init_engines() -> None:
    """Warm up engine registry on startup (non-blocking)."""
    from videoforge.engines.registry import EngineRegistry

    registry = EngineRegistry()
    await registry.discover_available()
    logger.info("Engine registry initialized: %s", registry.available_names())


async def bootstrap_admin() -> None:
    """Ensure the admin account exists on startup."""
    from videoforge.services.auth_service import AuthService

    await AuthService.ensure_admin()
    logger.info("Admin bootstrap completed")


def register_lifespan(app: FastAPI) -> None:
    """Attach lifespan handlers to the app (call from main)."""

    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        logger.info("VideoForge Studio starting up...")
        await init_engines()
        await bootstrap_admin()
        yield
        logger.info("VideoForge Studio shutting down.")

    app.router.lifespan_context = lifespan
