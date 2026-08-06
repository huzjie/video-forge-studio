"""Jobs & videos API tests."""
from __future__ import annotations

import asyncio

import pytest


async def _setup(client) -> tuple[dict[str, str], int]:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "job@example.com",
            "username": "jobuser",
            "password": "password123",
        },
    )
    assert resp.status_code == 201
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "jobuser", "password": "password123"},
    )
    headers = {"Authorization": f"Bearer {resp.json()['access_token']}"}
    resp = await client.post(
        "/api/v1/projects", json={"name": "Job Project"}, headers=headers
    )
    return headers, resp.json()["id"]


@pytest.mark.asyncio
async def test_create_job_mock_engine(client) -> None:
    headers, project_id = await _setup(client)

    resp = await client.post(
        "/api/v1/jobs",
        json={
            "project_id": project_id,
            "engine": "mock",
            "prompt": "api test video",
            "parameters": {"duration_seconds": 3, "width": 640, "height": 360},
        },
        headers=headers,
    )
    assert resp.status_code == 202
    job = resp.json()
    assert job["status"] in ("queued", "running")
    assert job["id"]

    # Wait for completion
    for _ in range(50):
        await asyncio.sleep(0.1)
        resp = await client.get(f"/api/v1/jobs/{job['id']}", headers=headers)
        if resp.json()["status"] in ("succeeded", "failed"):
            break

    data = resp.json()
    assert data["status"] == "succeeded"
    assert data["video_id"] is not None


@pytest.mark.asyncio
async def test_create_job_rejects_unsupported_resolution(client) -> None:
    headers, project_id = await _setup(client)

    resp = await client.post(
        "/api/v1/jobs",
        json={
            "project_id": project_id,
            "engine": "mock",
            "prompt": "unsupported resolution",
            "parameters": {"width": 1000, "height": 500},
        },
        headers=headers,
    )

    assert resp.status_code == 400
    detail = resp.json()["detail"]
    assert "Unsupported resolution 1000x500" in detail
    assert "640x360" in detail


@pytest.mark.asyncio
async def test_videos_list_and_get(client) -> None:
    headers, project_id = await _setup(client)

    resp = await client.post(
        "/api/v1/jobs",
        json={"project_id": project_id, "engine": "mock", "prompt": "video list test"},
        headers=headers,
    )
    job_id = resp.json()["id"]

    for _ in range(50):
        await asyncio.sleep(0.1)
        resp = await client.get(f"/api/v1/jobs/{job_id}", headers=headers)
        if resp.json()["status"] == "succeeded":
            break

    resp = await client.get("/api/v1/videos", headers=headers)
    assert resp.status_code == 200
    videos = resp.json()["items"]
    assert len(videos) >= 1
    video_id = videos[0]["id"]

    resp = await client.get(f"/api/v1/videos/{video_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["engine"] == "mock"


@pytest.mark.asyncio
async def test_evaluate_video_api(client) -> None:
    headers, project_id = await _setup(client)
    resp = await client.post(
        "/api/v1/jobs",
        json={"project_id": project_id, "engine": "mock", "prompt": "eval test"},
        headers=headers,
    )
    job_id = resp.json()["id"]
    for _ in range(50):
        await asyncio.sleep(0.1)
        resp = await client.get(f"/api/v1/jobs/{job_id}", headers=headers)
        if resp.json()["status"] == "succeeded":
            break
    video_id = resp.json()["video_id"]

    resp = await client.post(f"/api/v1/evaluations/video/{video_id}", headers=headers)
    assert resp.status_code == 201
    evaluation = resp.json()
    assert evaluation["overall_score"] is not None
    assert evaluation["metrics"] is not None
    assert evaluation["passed"] is not None
