"""Evaluation endpoints."""
from __future__ import annotations

from fastapi import APIRouter, status

from videoforge.api.deps import CurrentUser, DbSession
from videoforge.api.errors import not_found
from videoforge.schemas.common import Message
from videoforge.schemas.evaluation import EvaluationRead
from videoforge.services.evaluation_service import EvaluationService
from videoforge.services.video_service import VideoService

router = APIRouter()


@router.post("/video/{video_id}", response_model=EvaluationRead, status_code=status.HTTP_201_CREATED)
async def evaluate_video(
    video_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> EvaluationRead:
    """Run quality evaluation for a video (creates a new Evaluation row)."""
    video = await VideoService.get_owned(session, video_id, current_user.id)
    if video is None:
        raise not_found("Video not found")
    evaluation = await EvaluationService.evaluate_video(session, video)
    return _to_read(evaluation)


@router.get("/video/{video_id}", response_model=list[EvaluationRead])
async def list_video_evaluations(
    video_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> list[EvaluationRead]:
    video = await VideoService.get_owned(session, video_id, current_user.id)
    if video is None:
        raise not_found("Video not found")
    evaluations = await EvaluationService.list_for_video(session, video_id)
    return [_to_read(e) for e in evaluations]


@router.get("/video/{video_id}/latest", response_model=EvaluationRead)
async def latest_evaluation(
    video_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> EvaluationRead:
    video = await VideoService.get_owned(session, video_id, current_user.id)
    if video is None:
        raise not_found("Video not found")
    evaluation = await EvaluationService.get_for_video(session, video_id)
    if evaluation is None:
        raise not_found("No evaluation yet for this video")
    return _to_read(evaluation)


def _to_read(evaluation) -> EvaluationRead:
    """Build EvaluationRead from ORM object, decoding metrics_json safely."""
    import json

    from videoforge.db.models.evaluation import Evaluation as EvalModel

    metrics: dict | None = None
    if evaluation.metrics_json:
        try:
            metrics = json.loads(evaluation.metrics_json)
        except (json.JSONDecodeError, TypeError):
            metrics = None

    fields = {
        c.name: getattr(evaluation, c.name)
        for c in EvalModel.__table__.columns
        if c.name != "metrics_json"
    }
    fields["metrics"] = metrics
    return EvaluationRead.model_construct(**fields)
