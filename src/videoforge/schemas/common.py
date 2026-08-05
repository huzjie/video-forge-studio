"""Common schemas: pagination, message, health."""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class Message(BaseModel):
    """Generic message response."""

    detail: str


class Page(BaseModel, Generic[T]):
    """Paginated response wrapper."""

    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int


class HealthLive(BaseModel):
    """Liveness probe payload."""

    status: str = "ok"
    service: str
    version: str
    timestamp: str


class HealthReady(BaseModel):
    """Readiness probe payload."""

    status: str
    checks: dict[str, str]


class HealthMetrics(BaseModel):
    """System metrics payload."""

    status: str = "ok"
    metrics: dict[str, float | int | str]


def paginate(items: list[T], total: int, page: int, page_size: int) -> Page[T]:
    """Build a Page instance with computed pages."""
    pages = max(1, -(-total // page_size)) if total else 0
    return Page(items=items, total=total, page=page, page_size=page_size, pages=pages)


__all__ = ["Message", "Page", "HealthLive", "HealthReady", "HealthMetrics", "paginate"]
