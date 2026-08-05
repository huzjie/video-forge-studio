"""Smoke test script: boots the API and exercises the core pipeline over HTTP."""
from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))


async def main() -> int:
    from httpx import ASGITransport, AsyncClient

    from videoforge.db import models as _  # noqa: F401 - register models
    from videoforge.db.base import Base
    from videoforge.db.session import engine
    from videoforge.main import app

    # Ensure tables exist before serving requests
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Liveness
        r = await client.get("/api/v1/health/live")
        assert r.status_code == 200, r.text
        print("[1/6] ✅ liveness")

        # 2. Register + login
        r = await client.post(
            "/api/v1/auth/register",
            json={"email": "smoke@example.com", "username": "smokeuser", "password": "password123"},
        )
        print("[2/6] ✅ register" if r.status_code == 201 else f"❌ {r.text}")
        r = await client.post(
            "/api/v1/auth/login", data={"username": "smokeuser", "password": "password123"}
        )
        assert r.status_code == 200
        headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
        print("[3/6] ✅ login")

        # 3. Create project
        r = await client.post("/api/v1/projects", json={"name": "Smoke Project"}, headers=headers)
        assert r.status_code == 201
        project_id = r.json()["id"]
        print("[4/6] ✅ project")

        # 4. Generate script
        r = await client.post(
            "/api/v1/scripts/generate",
            json={"project_id": project_id, "topic": "smoke test", "duration_seconds": 10},
            headers=headers,
        )
        assert r.status_code == 200
        print("[5/6] ✅ script generation")

        # 5. Generation job (mock) + wait
        r = await client.post(
            "/api/v1/jobs",
            json={"project_id": project_id, "engine": "mock", "prompt": "smoke video"},
            headers=headers,
        )
        assert r.status_code == 202
        job_id = r.json()["id"]
        for _ in range(80):
            await asyncio.sleep(0.15)
            r = await client.get(f"/api/v1/jobs/{job_id}", headers=headers)
            if r.json()["status"] in ("succeeded", "failed"):
                break
        status = r.json()["status"]
        assert status == "succeeded", r.json()
        video_id = r.json()["video_id"]

        # 6. Evaluation
        r = await client.post(f"/api/v1/evaluations/video/{video_id}", headers=headers)
        assert r.status_code == 201
        eval_data = r.json()
        print(f"[6/6] ✅ evaluation score={eval_data['overall_score']:.2f} passed={eval_data['passed']}")

        print("\n🎉 Smoke test passed! Pipeline: auth → project → script → job → video → eval")
        return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
