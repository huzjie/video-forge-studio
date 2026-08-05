"""Generation orchestration service - creates jobs and dispatches to Celery.

Critical path of the platform: API -> job record -> Celery task -> engine.
When Celery/Redis is unavailable (e.g. SQLite-only local dev), falls back to
running the engine inline in a background asyncio task so the platform still
works end-to-end.
"""
from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.config.constants import (
    JOB_STATUS_QUEUED,
    JOB_STATUS_RUNNING,
)
from videoforge.db.models.generation_job import GenerationJob
from videoforge.schemas.job import JobCreate
from videoforge.utils.ids import new_job_id

logger = logging.getLogger(__name__)


class GenerationService:
    """Create and dispatch generation jobs."""

    @staticmethod
    def _redis_available() -> bool:
        """Quickly probe whether Redis (Celery broker) is reachable."""
        try:
            import socket
            import urllib.parse

            from videoforge.config.settings import get_settings

            url = urllib.parse.urlparse(get_settings().redis_url)
            host, port = url.hostname or "localhost", url.port or 6379
            with socket.create_connection((host, port), timeout=1.0):
                return True
        except Exception:  # noqa: BLE001
            return False

    @staticmethod
    def _dispatch(job: GenerationJob) -> str | None:
        """Dispatch to Celery; returns celery task id or None if unavailable."""
        if not GenerationService._redis_available():
            logger.warning("Redis broker unreachable; will run inline.")
            return None
        try:
            from videoforge.workers.tasks.generation import run_generation_task

            task = run_generation_task.delay(job_id=job.id)
            return task.id
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Celery dispatch unavailable (%s); will run inline.", exc
            )
            return None

    @staticmethod
    def _schedule_inline(job: GenerationJob) -> None:
        """Run the job inline in a background task (dev / no-Celery mode)."""
        from videoforge.workers.tasks.generation import _execute_job

        async def _runner() -> None:
            await asyncio.sleep(0.1)
            try:
                await _execute_job(job.id)
            except Exception as exc:  # noqa: BLE001
                logger.exception("Inline job %s failed: %s", job.id, exc)

        asyncio.create_task(_runner())

    @classmethod
    async def create_job(
        cls,
        session: AsyncSession,
        user_id: int,
        data: JobCreate,
    ) -> GenerationJob:
        """Persist a job and dispatch it for execution."""
        now = datetime.now(timezone.utc)
        job = GenerationJob(
            id=new_job_id(),
            project_id=data.project_id,
            user_id=user_id,
            engine=data.engine,
            model=data.model,
            prompt=data.prompt,
            negative_prompt=data.negative_prompt,
            parameters_json=json.dumps(data.parameters.model_dump()),
            status=JOB_STATUS_QUEUED,
            progress=0.0,
            created_at=now,
        )
        session.add(job)
        await session.commit()
        await session.refresh(job)

        celery_id = cls._dispatch(job)
        if celery_id:
            job.celery_task_id = celery_id
            await session.commit()
        else:
            cls._schedule_inline(job)
            job.status = JOB_STATUS_RUNNING
            job.started_at = now
            await session.commit()

        return job

    @staticmethod
    async def get_job(
        session: AsyncSession, job_id: str, user_id: int
    ) -> GenerationJob | None:
        from sqlalchemy import select

        result = await session.execute(
            select(GenerationJob).where(
                GenerationJob.id == job_id, GenerationJob.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_jobs(
        session: AsyncSession,
        user_id: int,
        status: str | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> list[GenerationJob]:
        from sqlalchemy import select

        stmt = (
            select(GenerationJob)
            .where(GenerationJob.user_id == user_id)
            .order_by(GenerationJob.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        if status:
            stmt = stmt.where(GenerationJob.status == status)
        result = await session.execute(stmt)
        return list(result.scalars().all())


__all__ = ["GenerationService"]
