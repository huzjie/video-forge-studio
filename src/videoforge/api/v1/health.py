"""Health check endpoints: liveness, readiness, metrics."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter

from videoforge import __version__
from videoforge.config.settings import get_settings
from videoforge.schemas.common import HealthLive, HealthMetrics, HealthReady

router = APIRouter()
settings = get_settings()


@router.get("/health/live", response_model=HealthLive, summary="Liveness probe")
async def liveness() -> HealthLive:
    return HealthLive(
        service=settings.app_name,
        version=__version__,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/health/ready", response_model=HealthReady, summary="Readiness probe")
async def readiness() -> HealthReady:
    checks: dict[str, str] = {"app": "ok"}

    # DB check (best-effort)
    try:
        from videoforge.db.session import SessionLocal
        from sqlalchemy import text

        async with SessionLocal() as session:
            await session.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:  # noqa: BLE001
        checks["database"] = "unavailable"

    # Redis check (best-effort; optional in dev)
    try:
        import redis.asyncio as aioredis

        r = aioredis.from_url(settings.redis_url)
        await r.ping()
        await r.aclose()
        checks["redis"] = "ok"
    except Exception:  # noqa: BLE001
        checks["redis"] = "unavailable"

    status_code = "ok" if checks["database"] == "ok" else "degraded"
    return HealthReady(status=status_code, checks=checks)


@router.get("/health/metrics", response_model=HealthMetrics, summary="Runtime metrics")
async def metrics() -> HealthMetrics:
    return HealthMetrics(metrics={"version": __version__, "engines": settings.engine_list})
