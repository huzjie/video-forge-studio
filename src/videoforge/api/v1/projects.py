"""Project endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.api.deps import CurrentUser, DbSession, PageParams
from videoforge.api.errors import not_found
from videoforge.schemas.common import Message, Page
from videoforge.schemas.project import (
    ProjectCreate,
    ProjectRead,
    ProjectUpdate,
)
from videoforge.services.project_service import ProjectService

router = APIRouter()


async def _to_read(session, project) -> ProjectRead:
    """Build a ProjectRead with live video/job counts."""
    video_count, job_count = await ProjectService.counts(session, project.id)
    data = ProjectRead.model_validate(project).model_dump()
    data["video_count"] = video_count
    data["job_count"] = job_count
    return ProjectRead(**data)


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    data: ProjectCreate,
    current_user: CurrentUser,
    session: DbSession,
) -> ProjectRead:
    project = await ProjectService.create(session, current_user.id, data)
    return await _to_read(session, project)


@router.get("", response_model=Page[ProjectRead])
async def list_projects(
    current_user: CurrentUser,
    session: DbSession,
    params: PageParams,
) -> Page[ProjectRead]:
    page, page_size = params
    projects = await ProjectService.list_for_user(
        session, current_user.id, skip=(page - 1) * page_size, limit=page_size
    )
    total = len(projects)
    items: list[ProjectRead] = []
    for project in projects:
        items.append(await _to_read(session, project))
    pages = max(1, -(-total // page_size)) if total else 0
    return Page(items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.get("/{project_id}", response_model=ProjectRead)
async def get_project(
    project_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> ProjectRead:
    project = await ProjectService.get_owned(session, project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")
    return await _to_read(session, project)


@router.put("/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: int,
    data: ProjectUpdate,
    current_user: CurrentUser,
    session: DbSession,
) -> ProjectRead:
    project = await ProjectService.get_owned(session, project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")
    updated = await ProjectService.update(session, project, data)
    return await _to_read(session, updated)


@router.delete("/{project_id}", response_model=Message)
async def delete_project(
    project_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> Message:
    project = await ProjectService.get_owned(session, project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")
    await ProjectService.delete(session, project)
    return Message(detail="Project deleted")
