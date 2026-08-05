"""Generic OpenAI-compatible video generation engine adapter.

Works with any provider exposing a ``POST /v1/videos/generations`` endpoint
following the OpenAI-style request/response contract (e.g. local vLLM/SGLang
video backends, proxy gateways). Configure via
``OPENAI_COMPATIBLE_API_KEY`` and ``OPENAI_COMPATIBLE_API_BASE``.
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


class OpenAICompatibleEngine(BaseEngine):
    """OpenAI-compatible video endpoint adapter (vLLM/SGLang/gateway)."""

    engine_id = "openai_compatible"
    display_name = "OpenAI-Compatible Endpoint"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.getenv("OPENAI_COMPATIBLE_API_KEY", "")
        self.api_base = os.getenv("OPENAI_COMPATIBLE_API_BASE", "")
        self.model = os.getenv("OPENAI_COMPATIBLE_MODEL", "")
        self._timeout = httpx.Timeout(300.0, connect=10.0)

    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supports_image_input=True,
            supports_negative_prompt=True,
            supports_seed=True,
            max_duration_seconds=60.0,
            supported_resolutions=[(640, 360), (1280, 720), (1920, 1080)],
            requires_api_key=True,
        )

    def configured(self) -> bool:
        return bool(self.api_base) and bool(self.model)

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    async def ping(self) -> bool:
        if not self.configured():
            return False
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{self.api_base}/v1/models", headers=self._headers())
                return resp.status_code < 500
        except Exception:  # noqa: BLE001
            return False

    @with_retry(exceptions=(httpx.TransportError,), attempts=3)
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        if not self.configured():
            raise ConfigurationError(
                "OpenAI-compatible endpoint not configured (OPENAI_COMPATIBLE_API_BASE/MODEL)"
            )

        payload = {
            "model": self.model,
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt,
            "size": f"{request.width}x{request.height}",
            "duration": int(request.duration_seconds),
            "seed": request.seed,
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
            raise GenerationTimeoutError("OpenAI-compatible generation timed out") from exc

        # OpenAI style: data[0].url
        video_url = None
        if data.get("data") and isinstance(data["data"], list):
            video_url = data["data"][0].get("url") or data["data"][0].get("video_url")
        video_url = video_url or data.get("video_url") or data.get("url")

        return GenerationResult(
            url=video_url,
            width=request.width,
            height=request.height,
            duration_seconds=request.duration_seconds,
            metadata={"engine": self.engine_id, "raw_id": data.get("id")},
        )
