"""Maintenance tasks: cleanup of stale jobs and old media files."""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select

from videoforge.config.constants import (
    JOB_STATUS_FAILED,
    JOB_STATUS_RUNNING,
    JOB_STATUS_SUCCEEDED,
)
from videoforge.workers.celery_app import celery_app

logger = logging.getLogger(__name__)

STALE_TIMEOUT_MINUTES = 120
OLD_VIDEO_DAYS = 30


@celery_app.task(name="videoforge.workers.tasks.cleanup.cleanup_stale_jobs")
def cleanup_stale_jobs() -> dict:
    """Mark jobs stuck in running for too long as failed."""
    from videoforge.db.session import SessionLocal
    from videoforge.db.models.generation_job import GenerationJob

    async def _run() -> int:
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=STALE_TIMEOUT_MINUTES)
        async with SessionLocal() as session:
            result = await session.execute(
                select(GenerationJob).where(
                    GenerationJob.status == JOB_STATUS_RUNNING,
                    GenerationJob.started_at < cutoff,
                )
            )
            stale = list(result.scalars().all())
            for job in stale:
                job.status = JOB_STATUS_FAILED
                job.error_message = "Timed out (stale running job)"
                job.finished_at = datetime.now(timezone.utc)
            await session.commit()
            return len(stale)

    count = asyncio.run(_run())
    logger.info("Cleanup: marked %d stale jobs failed", count)
    return {"cleaned": count}


@celery_app.task(name="videoforge.workers.tasks.cleanup.purge_old_videos")
def purge_old_videos() -> dict:
    """Delete video records (and their files) older than retention window."""
    from videoforge.db.session import SessionLocal
    from videoforge.db.models.video import Video

    async def _run() -> int:
        cutoff = datetime.now(timezone.utc) - timedelta(days=OLD_VIDEO_DAYS)
        async with SessionLocal() as session:
            result = await session.execute(
                select(Video).where(Video.created_at < cutoff)
            )
            old = list(result.scalars().all())
            for video in old:
                if video.file_path:
                    try:
                        from pathlib import Path

                        Path(video.file_path).unlink(missing_ok=True)
                    except OSError as exc:
                        logger.warning("Failed deleting %s: %s", video.file_path, exc)
            if old:
                await session.execute(
                    delete(Video).where(Video.id.in_([v.id for v in old]))
                )
                await session.commit()
            return len(old)

    count = asyncio.run(_run())
    logger.info("Purge: removed %d old videos", count)
    return {"purged": count}


__all__ = ["cleanup_stale_jobs", "purge_old_videos"]
