"""Structured logging configuration."""
from __future__ import annotations

import logging
import sys
from typing import Optional

from videoforge.config.settings import get_settings


def setup_logging(level: Optional[int] = None) -> None:
    """Configure root logging with a console handler.

    Uses a clean formatter with correlation-friendly fields. Call once at
    process startup (entrypoints / CLI / tests).
    """
    settings = get_settings()
    log_level = level or (logging.DEBUG if settings.debug else logging.INFO)

    root = logging.getLogger()
    root.setLevel(log_level)

    # Avoid duplicate handlers on repeated calls (e.g. tests)
    for handler in list(root.handlers):
        root.removeHandler(handler)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    root.addHandler(handler)

    # Quiet noisy third-party loggers
    for noisy in ("uvicorn.access", "httpx", "httpcore", "asyncio"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


__all__ = ["setup_logging"]
