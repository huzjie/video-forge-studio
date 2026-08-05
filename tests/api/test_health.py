"""Health endpoints API tests."""
from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_liveness(client) -> None:
    resp = await client.get("/api/v1/health/live")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["service"] == "VideoForge Studio"


@pytest.mark.asyncio
async def test_root(client) -> None:
    resp = await client.get("/")
    assert resp.status_code == 200
    data = resp.json()
    assert "version" in data
    assert data["docs"] == "/docs"
