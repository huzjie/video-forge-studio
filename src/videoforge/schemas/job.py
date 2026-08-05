"""Generation job schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class GenerationParams(BaseModel):
    """Generation parameters passed to an engine."""

    width: int = Field(default=1280, ge=256, le=4096)
    height: int = Field(default=720, ge=256, le=4096)
    duration_seconds: float = Field(default=5.0, ge=1.0, le=60.0)
    fps: int = Field(default=24, ge=8, le=60)
    seed: int | None = None
    guidance_scale: float = Field(default=7.0, ge=0.0, le=20.0)
    steps: int = Field(default=30, ge=1, le=100)
    extra: dict[str, Any] | None = None


class JobCreate(BaseModel):
    """Create a generation job."""

    project_id: int | None = None
    engine: str = "mock"
    model: str | None = None
    prompt: str = Field(..., min_length=1, max_length=8000)
    negative_prompt: str | None = None
    parameters: GenerationParams = Field(default_factory=GenerationParams)


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    project_id: int | None
    user_id: int
    engine: str
    model: str | None
    prompt: str
    negative_prompt: str | None
    status: str
    progress: float
    error_message: str | None
    celery_task_id: str | None
    video_id: int | None
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None


class JobStatusUpdate(BaseModel):
    status: str
    progress: float | None = None
    error_message: str | None = None


__all__ = ["GenerationParams", "JobCreate", "JobRead", "JobStatusUpdate"]
