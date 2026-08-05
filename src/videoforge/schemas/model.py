"""Model registry schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ModelInfo(BaseModel):
    """Engine capability description exposed to clients."""

    engine: str
    name: str
    description: str
    capabilities: dict[str, Any]
    enabled: bool
    configured: bool


class ModelRegistryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    engine: str = Field(..., min_length=1, max_length=64)
    description: str | None = None
    capabilities: dict[str, Any] | None = None


class ModelRegistryCreate(ModelRegistryBase):
    pass


class ModelRegistryRead(ModelRegistryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_enabled: bool
    created_at: datetime


class EngineHealth(BaseModel):
    engine: str
    configured: bool
    reachable: bool | None = None
    latency_ms: int | None = None
    error: str | None = None


__all__ = ["ModelInfo", "ModelRegistryBase", "ModelRegistryCreate", "ModelRegistryRead", "EngineHealth"]
