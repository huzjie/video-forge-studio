"""Asset (upload) schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AssetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    user_id: int
    filename: str
    content_type: str | None
    size_bytes: int | None
    kind: str
    created_at: datetime


class AssetUploadResponse(BaseModel):
    id: int
    filename: str
    url: str


class AssetListParams(BaseModel):
    kind: str | None = None


__all__ = ["AssetRead", "AssetUploadResponse", "AssetListParams"]
