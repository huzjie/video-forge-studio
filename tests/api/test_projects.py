"""Project & script API tests."""
from __future__ import annotations

import pytest


async def _auth_headers(client) -> dict[str, str]:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "proj@example.com",
            "username": "projuser",
            "password": "password123",
        },
    )
    assert resp.status_code == 201
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "projuser", "password": "password123"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_project_crud(client) -> None:
    headers = await _auth_headers(client)

    # Create
    resp = await client.post(
        "/api/v1/projects",
        json={"name": "My Project", "description": "test"},
        headers=headers,
    )
    assert resp.status_code == 201
    project_id = resp.json()["id"]
    assert resp.json()["owner_id"] == 1

    # List
    resp = await client.get("/api/v1/projects", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] == 1

    # Get
    resp = await client.get(f"/api/v1/projects/{project_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "My Project"

    # Update
    resp = await client.put(
        f"/api/v1/projects/{project_id}",
        json={"name": "Renamed"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Renamed"

    # Delete
    resp = await client.delete(f"/api/v1/projects/{project_id}", headers=headers)
    assert resp.status_code == 200

    # 404 after delete
    resp = await client.get(f"/api/v1/projects/{project_id}", headers=headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_script_generation_api(client) -> None:
    headers = await _auth_headers(client)
    resp = await client.post(
        "/api/v1/projects", json={"name": "Script Project"}, headers=headers
    )
    project_id = resp.json()["id"]

    resp = await client.post(
        "/api/v1/scripts/generate",
        json={
            "project_id": project_id,
            "topic": "未来科技城市",
            "genre": "科技宣传",
            "duration_seconds": 20.0,
        },
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"]
    assert data["scenes"]
    assert len(data["scenes"]) >= 2
