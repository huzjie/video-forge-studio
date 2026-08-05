"""Script endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from videoforge.api.deps import CurrentUser, DbSession
from videoforge.api.errors import not_found
from videoforge.schemas.common import Page, paginate
from videoforge.schemas.script import (
    ScriptCreate,
    ScriptGenerateRequest,
    ScriptGenerateResponse,
    ScriptRead,
)
from videoforge.services.script_service import ScriptService

router = APIRouter()


@router.post("", response_model=ScriptRead, status_code=status.HTTP_201_CREATED)
async def create_script(
    data: ScriptCreate,
    current_user: CurrentUser,
    session: DbSession,
) -> ScriptRead:
    from videoforge.services.project_service import ProjectService

    project = await ProjectService.get_owned(session, data.project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")
    script = await ScriptService.create(session, current_user.id, data)
    return ScriptRead.model_validate(script)


@router.post("/generate", response_model=ScriptGenerateResponse)
async def generate_script(
    data: ScriptGenerateRequest,
    current_user: CurrentUser,
    session: DbSession,
) -> ScriptGenerateResponse:
    from videoforge.services.project_service import ProjectService

    project = await ProjectService.get_owned(session, data.project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")

    script = await ScriptService.generate_and_create(
        session,
        user_id=current_user.id,
        project_id=data.project_id,
        topic=data.topic,
        genre=data.genre,
        duration_seconds=data.duration_seconds,
        language=data.language,
    )
    scenes = await ScriptService.scenes(script)
    return ScriptGenerateResponse(
        id=script.id, title=script.title, content=script.content, scenes=scenes
    )


@router.get("/project/{project_id}", response_model=list[ScriptRead])
async def list_project_scripts(
    project_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> list[ScriptRead]:
    from videoforge.services.project_service import ProjectService

    project = await ProjectService.get_owned(session, project_id, current_user.id)
    if project is None:
        raise not_found("Project not found")
    scripts = await ScriptService.list_for_project(session, project_id)
    return [ScriptRead.model_validate(s) for s in scripts]


@router.get("/{script_id}", response_model=ScriptRead)
async def get_script(
    script_id: int,
    current_user: CurrentUser,
    session: DbSession,
) -> ScriptRead:
    script = await ScriptService.get(session, script_id)
    if script is None:
        raise not_found("Script not found")
    return ScriptRead.model_validate(script)
