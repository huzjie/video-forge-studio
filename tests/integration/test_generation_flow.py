"""End-to-end generation flow: user -> job -> mock engine -> video -> eval."""
from __future__ import annotations

import asyncio

import pytest

from videoforge.config.constants import JOB_STATUS_SUCCEEDED
from videoforge.schemas.job import GenerationParams, JobCreate


@pytest.mark.asyncio
async def test_full_generation_flow(db_session) -> None:
    from videoforge.db.models.generation_job import GenerationJob
    from videoforge.db.models.user import User
    from videoforge.db.session import SessionLocal as FreshSession
    from videoforge.schemas.project import ProjectCreate
    from videoforge.services.evaluation_service import EvaluationService
    from videoforge.services.generation_service import GenerationService
    from videoforge.services.project_service import ProjectService
    from videoforge.services.video_service import VideoService

    # 1. Create user
    user = User(
        email="flow@example.com",
        username="flowuser",
        hashed_password="x",
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    # 2. Create project
    project = await ProjectService.create(
        db_session, user.id, ProjectCreate(name="Flow Project")
    )

    # 3. Create generation job (mock engine inline execution)
    job = await GenerationService.create_job(
        db_session,
        user.id,
        JobCreate(
            project_id=project.id,
            engine="mock",
            prompt="test flow video",
            parameters=GenerationParams(duration_seconds=3.0, width=640, height=360),
        ),
    )
    assert job.id
    assert job.status in ("queued", "running")

    # 4. Inline execution happens in background; poll DB until succeeded.
    #    NOTE: open a fresh session per poll because SessionLocal uses
    #    expire_on_commit=False and the fixture session would cache stale state.
    refreshed: GenerationJob | None = None
    for _ in range(100):
        await asyncio.sleep(0.1)
        async with FreshSession() as poll_session:
            refreshed = await poll_session.get(GenerationJob, job.id)
            if refreshed and refreshed.status == JOB_STATUS_SUCCEEDED:
                break

    assert refreshed is not None
    assert refreshed.status == JOB_STATUS_SUCCEEDED
    assert refreshed.video_id is not None

    # 5. Video created with real file (fresh session to avoid stale identity map)
    async with FreshSession() as poll_session:
        video = await VideoService.get_owned(
            poll_session, refreshed.video_id, user.id
        )
        assert video is not None
        assert video.file_path
        assert video.engine == "mock"

        # 6. Evaluation ran automatically
        evaluation = await EvaluationService.get_for_video(poll_session, video.id)
        assert evaluation is not None
        assert evaluation.overall_score is not None
        assert evaluation.passed is not None
