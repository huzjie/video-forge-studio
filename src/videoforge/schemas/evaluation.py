"""Evaluation schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class EvaluationRequest(BaseModel):
    """Trigger evaluation for a video."""

    video_id: int
    method: str = "rule_based"


class EvaluationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    job_id: str | None
    method: str
    overall_score: float | None
    metrics: dict[str, Any] | None
    report: str | None
    passed: bool | None
    created_at: datetime


class EvaluationCreate(BaseModel):
    video_id: int
    job_id: str | None = None
    method: str = "rule_based"
    overall_score: float
    metrics: dict[str, Any]
    report: str | None = None
    passed: bool


__all__ = ["EvaluationRequest", "EvaluationRead", "EvaluationCreate"]
