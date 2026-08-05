"""VideoForge Studio - FastAPI application entrypoint."""
from __future__ import annotations

import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from videoforge import __version__
from videoforge.api.v1.router import api_router
from videoforge.config.logging import setup_logging
from videoforge.config.settings import get_settings
from videoforge.core.events import register_lifespan

setup_logging()
logger = logging.getLogger(__name__)
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description=(
        "VideoForge Studio - Enterprise-grade open-source video generation "
        "platform: MiniMax H3 / Wan / CogVideoX / HunyuanVideo orchestration, "
        "LLM prompt engineering, async job queue, quality evaluation, web console."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/api/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lifespan (engine init + admin bootstrap)
register_lifespan(app)

# API router
app.include_router(api_router, prefix="/api/v1")

# Static media (generated videos / uploads)
_media_dirs = [
    (settings.output_dir, "/media/outputs"),
    (settings.upload_dir, "/media/uploads"),
]
for _dir, _prefix in _media_dirs:
    _p = Path(_dir)
    try:
        _p.mkdir(parents=True, exist_ok=True)
        app.mount(_prefix, StaticFiles(directory=str(_p)), name=_prefix.lstrip("/"))
    except Exception as exc:  # noqa: BLE001
        logger.warning("Failed to mount %s: %s", _prefix, exc)


@app.get("/", include_in_schema=False)
async def root() -> dict:
    return {
        "service": settings.app_name,
        "version": __version__,
        "docs": "/docs",
        "health": "/api/v1/health/live",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("videoforge.main:app", host="0.0.0.0", port=8000, reload=settings.debug)
