"""Generation job endpoints."""
from __future__ import annotations

from fastapi import APIRouter, status

from videoforge.api.deps import CurrentUser, DbSession, PageParams
from videoforge.api.errors import bad_request, not_found
from videoforge.engines.base import ConfigurationError
from videoforge.engines.registry import EngineRegistry
from videoforge.schemas.common import Message, Page
from videoforge.schemas.job import JobCreate, JobRead
from videoforge.services.generation_service import GenerationService

router = APIRouter()


@router.post("", response_model=JobRead, status_code=status.HTTP_202_ACCEPTED)
async def create_job(
    data: JobCreate,
    current_user: CurrentUser,
    session: DbSession,
) -> JobRead:
    """Submit a generation job; returns immediately with status queued."""
    width = data.parameters.width
    height = data.parameters.height
    try:
        engine = EngineRegistry().get(data.engine)
        supported = engine.capabilities().supported_resolutions
    except ConfigurationError:
        raise bad_request(f"Unknown engine: {data.engine}") from None
    if (width, height) not in supported:
        sizes = ", ".join(f"{w}x{h}" for w, h in supported)
        raise bad_request(
            f"Unsupported resolution {width}x{height}. Supported resolutions: {sizes}"
        )

    if data.project_id is not None:
        from videoforge.services.project_service import ProjectService

        project = await ProjectService.get_owned(session, data.project_id, current_user.id)
        if project is None:
            raise not_found("Project not found")

    job = await GenerationService.create_job(session, current_user.id, data)
    return JobRead.model_validate(job)


@router.get("", response_model=Page[JobRead])
async def list_jobs(
    current_user: CurrentUser,
    session: DbSession,
    params: PageParams,
    status_filter: str | None = None,
) -> Page[JobRead]:
    page, page_size = params
    jobs = await GenerationService.list_jobs(
        session,
        current_user.id,
        status=status_filter,
        skip=(page - 1) * page_size,
        limit=page_size,
    )
    items = [JobRead.model_validate(j) for j in jobs]
    total = len(items)  # best-effort for current page (see service for full count)
    return Page(items=items, total=total, page=page, page_size=page_size, pages=max(1, -(-total // page_size)) if total else 0)


@router.get("/{job_id}", response_model=JobRead)
async def get_job(
    job_id: str,
    current_user: CurrentUser,
    session: DbSession,
) -> JobRead:
    job = await GenerationService.get_job(session, job_id, current_user.id)
    if job is None:
        raise not_found("Job not found")
    return JobRead.model_validate(job)


@router.post("/{job_id}/cancel", response_model=Message)
async def cancel_job(
    job_id: str,
    current_user: CurrentUser,
    session: DbSession,
) -> Message:
    from videoforge.config.constants import JOB_STATUS_CANCELLED, JOB_TERMINAL_STATES

    job = await GenerationService.get_job(session, job_id, current_user.id)
    if job is None:
        raise not_found("Job not found")
    if job.status in JOB_TERMINAL_STATES:
        return Message(detail=f"Job already in terminal state: {job.status}")
    if job.celery_task_id:
        try:
            from videoforge.workers.celery_app import celery_app

            celery_app.control.revoke(job.celery_task_id, terminate=False)
        except Exception:  # noqa: BLE001
            pass
    job.status = JOB_STATUS_CANCELLED
    await session.commit()
    return Message(detail="Job cancelled")
