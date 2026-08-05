"""MiniMax H3 engine adapter.

MiniMax H3 is an open-weight 138B video generation model (2K resolution,
consumer-GPU deployable). This adapter calls the official MiniMax platform
API (``api.minimaxi.com``). Configure via ``MINIMAX_API_KEY``.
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


class MiniMaxH3Engine(BaseEngine):
    """MiniMax H3 official API adapter."""

    engine_id = "minimax_h3"
    display_name = "MiniMax H3 (Open Video Model)"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.getenv("MINIMAX_API_KEY", "")
        self.api_base = os.getenv("MINIMAX_API_BASE", "https://api.minimaxi.com")
        self.model = os.getenv("MINIMAX_H3_MODEL", "minimax-video-01")
        self._timeout = httpx.Timeout(300.0, connect=10.0)

    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supports_negative_prompt=True,
            supports_seed=True,
            max_duration_seconds=30.0,
            supported_resolutions=[(1280, 720), (1920, 1080)],
            requires_api_key=True,
        )

    def configured(self) -> bool:
        return bool(self.api_key)

    async def ping(self) -> bool:
        if not self.configured():
            return False
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{self.api_base}/v1/engines", headers=self._headers()
                )
                return resp.status_code < 500
        except Exception:  # noqa: BLE001
            return False

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    @with_retry(exceptions=(httpx.TransportError,), attempts=3)
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        if not self.configured():
            raise ConfigurationError("MiniMax API key not configured (MINIMAX_API_KEY)")

        payload = {
            "model": self.model,
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt,
            "resolution": f"{request.width}x{request.height}",
            "duration": int(request.duration_seconds),
            "seed": request.seed,
            "guidance_scale": request.guidance_scale,
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(
                    f"{self.api_base}/v1/videos/generations",
                    headers=self._headers(),
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException as exc:
            raise GenerationTimeoutError("MiniMax H3 generation timed out") from exc

        # MiniMax returns an async task id; we poll once for the download URL.
        task_id = data.get("task_id") or data.get("id")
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
        """Poll task status until video_url is available."""
        for attempt in range(max_attempts):
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.get(
                    f"{self.api_base}/v1/videos/tasks/{task_id}",
                    headers=self._headers(),
                )
                if resp.status_code != 200:
                    continue
                data = resp.json()
                status = data.get("status", "").lower()
                if status in ("succeed", "success", "done"):
                    return data.get("video_url") or data.get("url")
                if status in ("fail", "failed", "error"):
                    logger.error("MiniMax H3 task %s failed: %s", task_id, data)
                    return None
            import asyncio

            await asyncio.sleep(5)
        return None
