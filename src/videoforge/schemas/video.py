"""Video schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class VideoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int | None
    job_id: str | None
    user_id: int
    title: str
    engine: str
    model: str | None
    file_path: str | None
    url: str | None
    duration_seconds: float | None
    width: int | None
    height: int | None
    size_bytes: int | None
    status: str
    metadata: dict[str, Any] | None
    created_at: datetime


class VideoUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=256)
    url: str | None = None


class VideoListParams(BaseModel):
    engine: str | None = None
    project_id: int | None = None
    status: str | None = None


__all__ = ["VideoRead", "VideoUpdate", "VideoListParams"]
