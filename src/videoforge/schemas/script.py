"""Script (story) schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ScriptBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=256)
    genre: str | None = None
    content: str = Field(..., min_length=1)
    language: str = "zh"
    metadata: dict[str, Any] | None = None


class ScriptCreate(ScriptBase):
    project_id: int


class ScriptRead(ScriptBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    created_at: datetime


class ScriptGenerateRequest(BaseModel):
    """Request to generate a script via LLM/templates."""

    project_id: int
    topic: str = Field(..., min_length=1, max_length=512)
    genre: str = "科技宣传"
    duration_seconds: float = Field(default=30.0, ge=5.0, le=600.0)
    language: str = "zh"


class ScriptGenerateResponse(BaseModel):
    id: int
    title: str
    content: str
    scenes: list[dict[str, Any]]


__all__ = [
    "ScriptBase",
    "ScriptCreate",
    "ScriptRead",
    "ScriptGenerateRequest",
    "ScriptGenerateResponse",
]
