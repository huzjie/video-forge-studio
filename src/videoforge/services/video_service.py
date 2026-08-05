"""Video artifact service - records produced videos and serves metadata."""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.db.models.video import Video
from videoforge.schemas.video import VideoRead, VideoUpdate

logger = logging.getLogger(__name__)


class VideoService:
    @staticmethod
    async def create(
        session: AsyncSession,
        *,
        user_id: int,
        title: str,
        engine: str,
        model: str | None,
        project_id: int | None,
        job_id: str | None,
        file_path: str | None,
        url: str | None,
        duration_seconds: float | None,
        width: int | None,
        height: int | None,
        size_bytes: int | None,
        metadata: dict | None = None,
    ) -> Video:
        video = Video(
            project_id=project_id,
            job_id=job_id,
            user_id=user_id,
            title=title,
            engine=engine,
            model=model,
            file_path=file_path,
            url=url,
            duration_seconds=duration_seconds,
            width=width,
            height=height,
            size_bytes=size_bytes,
            status="completed",
            metadata_json=json.dumps(metadata, ensure_ascii=False) if metadata else None,
            created_at=datetime.now(timezone.utc),
        )
        session.add(video)
        await session.commit()
        await session.refresh(video)
        return video

    @staticmethod
    async def get(session: AsyncSession, video_id: int) -> Video | None:
        return await session.get(Video, video_id)

    @staticmethod
    def to_read(video: Video) -> VideoRead:
        """Build a VideoRead schema, decoding metadata_json safely.

        Note: VideoRead has a ``metadata`` field while the ORM has both
        ``metadata_json`` and a SQLAlchemy ``metadata`` attribute; we build
        the schema from ORM column values explicitly to avoid the conflict.
        """
        metadata: dict | None = None
        if video.metadata_json:
            try:
                metadata = json.loads(video.metadata_json)
            except (json.JSONDecodeError, TypeError):
                metadata = None

        fields = {
            c.name: getattr(video, c.name)
            for c in Video.__table__.columns
            if c.name != "metadata_json"
        }
        fields["metadata"] = metadata
        return VideoRead.model_construct(**fields)

    @staticmethod
    async def get_owned(
        session: AsyncSession, video_id: int, user_id: int
    ) -> Video | None:
        result = await session.execute(
            select(Video).where(Video.id == video_id, Video.user_id == user_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_for_user(
        session: AsyncSession,
        user_id: int,
        engine: str | None = None,
        project_id: int | None = None,
        status: str | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Video]:
        stmt = (
            select(Video)
            .where(Video.user_id == user_id)
            .order_by(Video.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        if engine:
            stmt = stmt.where(Video.engine == engine)
        if project_id:
            stmt = stmt.where(Video.project_id == project_id)
        if status:
            stmt = stmt.where(Video.status == status)
        result = await session.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    async def update(
        session: AsyncSession, video: Video, data: VideoUpdate
    ) -> Video:
        if data.title is not None:
            video.title = data.title
        if data.url is not None:
            video.url = data.url
        await session.commit()
        await session.refresh(video)
        return video

    @staticmethod
    def metadata(video: Video) -> dict:
        if not video.metadata_json:
            return {}
        try:
            return json.loads(video.metadata_json)
        except json.JSONDecodeError:
            return {}


__all__ = ["VideoService"]
