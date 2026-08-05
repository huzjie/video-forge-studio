"""Evaluation tasks."""
from __future__ import annotations

import asyncio
import logging

from videoforge.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="videoforge.workers.tasks.evaluation.evaluate_video_task")
def evaluate_video_task(video_id: int) -> dict:
    """Evaluate a video by id (idempotent; creates a new Evaluation row)."""
    from videoforge.db.session import SessionLocal
    from videoforge.services.evaluation_service import EvaluationService

    async def _run() -> dict:
        async with SessionLocal() as session:
            from videoforge.db.models.video import Video

            video = await session.get(Video, video_id)
            if video is None:
                return {"video_id": video_id, "status": "not_found"}
            evaluation = await EvaluationService.evaluate_video(session, video)
            return {
                "video_id": video_id,
                "evaluation_id": evaluation.id,
                "passed": evaluation.passed,
            }

    return asyncio.run(_run())


__all__ = ["evaluate_video_task"]
