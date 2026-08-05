"""Zhipu CogVideoX engine adapter.

CogVideoX is Zhipu AI's open-source text/video-to-video generation model
family. This adapter targets the BigModel (open.bigmodel.cn) API.
Configure via ``COGVIDEO_API_KEY``.
"""
from __future__ import annotations

import logging
import os

import httpx

from videoforge.engines.base import (
    BaseEngine,
    ConfigurationError,
    EngineCapabilities,
    GenerationRequest,
    GenerationResult,
    GenerationTimeoutError,
)
from videoforge.utils.retry import with_retry

logger = logging.getLogger(__name__)


class CogVideoEngine(BaseEngine):
    """Zhipu CogVideoX (BigModel API) adapter."""

    engine_id = "cogvideo"
    display_name = "Zhipu CogVideoX"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.getenv("COGVIDEO_API_KEY", "")
        self.api_base = os.getenv("COGVIDEO_API_BASE", "https://open.bigmodel.cn")
        self.model = os.getenv("COGVIDEO_MODEL", "cogvideox-flash")
        self._timeout = httpx.Timeout(300.0, connect=10.0)

    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supports_image_input=False,
            supports_negative_prompt=False,
            supports_seed=True,
            max_duration_seconds=10.0,
            supported_resolutions=[(720, 480), (1280, 720)],
            requires_api_key=True,
        )

    def configured(self) -> bool:
        return bool(self.api_key)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def ping(self) -> bool:
        return self.configured()

    @with_retry(exceptions=(httpx.TransportError,), attempts=3)
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        if not self.configured():
            raise ConfigurationError("CogVideo API key not configured (COGVIDEO_API_KEY)")

        payload = {
            "model": self.model,
            "prompt": request.prompt,
            "image_size": f"{request.width}x{request.height}",
            "duration": int(request.duration_seconds),
            "seed": request.seed or -1,
            "guidance_scale": request.guidance_scale,
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(
                    f"{self.api_base}/api/paas/v4/videos/generations",
                    headers=self._headers(),
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException as exc:
            raise GenerationTimeoutError("CogVideo generation timed out") from exc

        task_id = data.get("id")
        video_url = data.get("video_url") or data.get("url")
        if not video_url and task_id:
            video_url = await self._poll_task(task_id)

        return GenerationResult(
            url=video_url,
            width=request.width,
            height=request.height,
            duration_seconds=request.duration_seconds,
            metadata={"engine": self.engine_id, "task_id": task_id},
        )

    async def _poll_task(self, task_id: str, max_attempts: int = 60) -> str | None:
        for _ in range(max_attempts):
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.get(
                    f"{self.api_base}/api/paas/v4/async-result/{task_id}",
                    headers=self._headers(),
                )
                if resp.status_code != 200:
                    continue
                data = resp.json()
                status = (data.get("task_status") or data.get("status") or "").lower()
                if status in ("success", "succeed", "done"):
                    return data.get("video_result") or data.get("video_url") or data.get("url")
                if status in ("fail", "failed", "error"):
                    logger.error("CogVideo task %s failed: %s", task_id, data)
                    return None
            import asyncio

            await asyncio.sleep(5)
        return None
