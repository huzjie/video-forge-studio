"""Alibaba Wan / Wan2.2 engine adapter.

Wan (万相) is Alibaba's open-source video generation family (Wan2.1/2.2,
text-to-video & image-to-video). This adapter targets DashScope's
compatible API. Configure via ``WAN_API_KEY``.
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


class WanEngine(BaseEngine):
    """Alibaba Wan (DashScope API) adapter."""

    engine_id = "wan"
    display_name = "Alibaba Wan (Wan2.x)"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.getenv("WAN_API_KEY", "")
        self.api_base = os.getenv("WAN_API_BASE", "https://dashscope.aliyuncs.com")
        self.model = os.getenv("WAN_MODEL", "wan2.2-t2v")
        self._timeout = httpx.Timeout(300.0, connect=10.0)

    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supports_image_input=True,
            supports_negative_prompt=True,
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
            "X-DashScope-Async": "enable",
        }

    async def ping(self) -> bool:
        return self.configured()

    @with_retry(exceptions=(httpx.TransportError,), attempts=3)
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        if not self.configured():
            raise ConfigurationError("Wan API key not configured (WAN_API_KEY)")

        # Wan2.2 t2v uses images[], video{} payload via async tasks API.
        input_payload: dict = {"prompt": request.prompt}
        if request.negative_prompt:
            input_payload["negative_prompt"] = request.negative_prompt
        if request.reference_image:
            input_payload["img_url"] = request.reference_image

        payload = {
            "model": self.model,
            "input": input_payload,
            "parameters": {
                "resolution": f"{request.width}x{request.height}",
                "duration": int(request.duration_seconds),
                "seed": request.seed or -1,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(
                    f"{self.api_base}/api/v1/services/aigc/video-generation/video-synthesis",
                    headers=self._headers(),
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException as exc:
            raise GenerationTimeoutError("Wan generation timed out") from exc

        task_id = data.get("output", {}).get("task_id") or data.get("task_id")
        video_url = data.get("output", {}).get("video_url") or data.get("url")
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
                    f"{self.api_base}/api/v1/tasks/{task_id}",
                    headers=self._headers(),
                )
                if resp.status_code != 200:
                    continue
                data = resp.json()
                output = data.get("output", {})
                status = (data.get("status") or output.get("task_status") or "").lower()
                if status in ("succeeded", "success", "done"):
                    return output.get("video_url") or output.get("url")
                if status in ("failed", "error", "canceled"):
                    logger.error("Wan task %s failed: %s", task_id, output)
                    return None
            import asyncio

            await asyncio.sleep(5)
        return None
