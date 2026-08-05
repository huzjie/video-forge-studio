"""Prompt template schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PromptTemplateBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    description: str | None = None
    template: str = Field(..., min_length=1)
    category: str = "general"


class PromptTemplateCreate(PromptTemplateBase):
    pass


class PromptTemplateUpdate(BaseModel):
    description: str | None = None
    template: str | None = None
    category: str | None = None


class PromptTemplateRead(PromptTemplateBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_system: bool
    created_at: datetime


class PromptEnhanceRequest(BaseModel):
    """Enhance a raw prompt using LLM or rule-based expansion."""

    prompt: str = Field(..., min_length=1, max_length=4000)
    style: str = "cinematic"
    negative_prompt: bool = True


class PromptEnhanceResponse(BaseModel):
    enhanced_prompt: str
    negative_prompt: str
    method: str


__all__ = [
    "PromptTemplateBase",
    "PromptTemplateCreate",
    "PromptTemplateUpdate",
    "PromptTemplateRead",
    "PromptEnhanceRequest",
    "PromptEnhanceResponse",
]
