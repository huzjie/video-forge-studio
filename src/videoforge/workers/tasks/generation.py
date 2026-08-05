"""Generation tasks - the heart of the platform.

Each job: load job -> run engine -> persist video -> schedule evaluation.
Includes an ``_execute_job`` async function reusable both by Celery and by
the inline (no-Celery) execution path used in local dev.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from videoforge.config.constants import (
    JOB_STATUS_FAILED,
    JOB_STATUS_RUNNING,
    JOB_STATUS_SUCCEEDED,
)
from videoforge.db.session import SessionLocal
from videoforge.engines.base import GenerationRequest
from videoforge.engines.registry import EngineRegistry
from videoforge.schemas.job import GenerationParams
from videoforge.services.evaluation_service import EvaluationService
from videoforge.services.video_service import VideoService
from videoforge.utils.ids import slugify

logger = logging.getLogger(__name__)

# Importing tasks module registers tasks on celery_app
from videoforge.workers.celery_app import celery_app  # noqa: E402


async def _execute_job(job_id: str) -> None:
    """Execute a generation job end-to-end (shared by Celery & inline)."""
    async with SessionLocal() as session:
        from sqlalchemy import select

        from videoforge.db.models.generation_job import GenerationJob

        result = await session.execute(
            select(GenerationJob).where(GenerationJob.id == job_id)
        )
        job = result.scalar_one_or_none()
        if job is None:
            logger.error("Job %s not found", job_id)
            return

        # Parse parameters
        params = GenerationParams()
        if job.parameters_json:
            try:
                params = GenerationParams(**json.loads(job.parameters_json))
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed parsing job params: %s", exc)

        job.status = JOB_STATUS_RUNNING
        job.started_at = datetime.now(timezone.utc)
        await session.commit()

        try:
            registry = EngineRegistry()
            engine = registry.get_enabled(job.engine)
            request = GenerationRequest.from_params(
                job.prompt, job.negative_prompt, params
            )
            result_out = await engine.generate(request)

            title = job.prompt[:80] or "generated video"
            video = await VideoService.create(
                session,
                user_id=job.user_id,
                title=title,
                engine=job.engine,
                model=job.model,
                project_id=job.project_id,
                job_id=job.id,
                file_path=result_out.file_path,
                url=result_out.url,
                duration_seconds=result_out.duration_seconds or params.duration_seconds,
                width=result_out.width or params.width,
                height=result_out.height or params.height,
                size_bytes=result_out.size_bytes,
                metadata={"prompt": job.prompt, **result_out.metadata},
            )
            job.video_id = video.id
            job.status = JOB_STATUS_SUCCEEDED
            job.progress = 1.0
            job.finished_at = datetime.now(timezone.utc)
            await session.commit()

            # Schedule evaluation (best-effort)
            try:
                await EvaluationService.evaluate_video(session, video)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Evaluation for video %s failed: %s", video.id, exc)

            logger.info("Job %s completed -> video %s", job.id, video.id)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Job %s failed", job.id)
            job.status = JOB_STATUS_FAILED
            job.error_message = str(exc)[:2000]
            job.finished_at = datetime.now(timezone.utc)
            await session.commit()


@celery_app.task(name="videoforge.workers.tasks.generation.run_generation_task", bind=True)
def run_generation_task(self, job_id: str) -> dict:
    """Celery entrypoint wrapping _execute_job."""
    import asyncio

    asyncio.run(_execute_job(job_id))
    return {"job_id": job_id, "status": "processed"}


@celery_app.task(name="videoforge.workers.tasks.generation.evaluate_after_generation")
def evaluate_after_generation(video_id: int) -> dict:
    """Re-run evaluation on an existing video (used by batch ops)."""
    import asyncio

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


__all__ = ["run_generation_task", "evaluate_after_generation", "_execute_job"]
