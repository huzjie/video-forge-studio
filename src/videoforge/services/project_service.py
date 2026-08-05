"""Project service."""
from __future__ import annotations

import json
import logging

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.db.models.generation_job import GenerationJob
from videoforge.db.models.project import Project
from videoforge.db.models.video import Video
from videoforge.schemas.project import ProjectCreate, ProjectUpdate

logger = logging.getLogger(__name__)


class ProjectService:
    @staticmethod
    async def create(
        session: AsyncSession, user_id: int, data: ProjectCreate
    ) -> Project:
        project = Project(
            name=data.name,
            description=data.description,
            owner_id=user_id,
            settings_json=json.dumps(data.settings) if data.settings else None,
        )
        session.add(project)
        await session.commit()
        await session.refresh(project)
        return project

    @staticmethod
    async def get(session: AsyncSession, project_id: int) -> Project | None:
        return await session.get(Project, project_id)

    @staticmethod
    async def get_owned(
        session: AsyncSession, project_id: int, user_id: int
    ) -> Project | None:
        """Get a project, scoped to the owning user."""
        result = await session.execute(
            select(Project).where(
                Project.id == project_id, Project.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_for_user(
        session: AsyncSession, user_id: int, skip: int = 0, limit: int = 50
    ) -> list[Project]:
        result = await session.execute(
            select(Project)
            .where(Project.owner_id == user_id)
            .order_by(Project.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    @staticmethod
    async def update(
        session: AsyncSession, project: Project, data: ProjectUpdate
    ) -> Project:
        if data.name is not None:
            project.name = data.name
        if data.description is not None:
            project.description = data.description
        if data.status is not None:
            project.status = data.status
        if data.settings is not None:
            project.settings_json = json.dumps(data.settings)
        await session.commit()
        await session.refresh(project)
        return project

    @staticmethod
    async def delete(session: AsyncSession, project: Project) -> None:
        await session.delete(project)
        await session.commit()

    @staticmethod
    async def counts(
        session: AsyncSession, project_id: int
    ) -> tuple[int, int]:
        """Return (video_count, job_count) for a project."""
        video_count = (
            await session.execute(
                select(func.count()).select_from(Video).where(Video.project_id == project_id)
            )
        ).scalar_one()
        job_count = (
            await session.execute(
                select(func.count())
                .select_from(GenerationJob)
                .where(GenerationJob.project_id == project_id)
            )
        ).scalar_one()
        return video_count, job_count


__all__ = ["ProjectService"]
