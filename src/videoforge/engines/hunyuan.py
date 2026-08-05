"""Tencent HunyuanVideo engine adapter.

HunyuanVideo (混元视频) is Tencent's open-source video generation model.
This adapter targets the Tencent Cloud Hunyuan API. Configure via
``HUNYUAN_API_KEY``.
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import os
import time as time_mod
from typing import Any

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


class HunyuanEngine(BaseEngine):
    """Tencent HunyuanVideo API adapter."""

    engine_id = "hunyuan"
    display_name = "Tencent HunyuanVideo"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = os.getenv("HUNYUAN_API_KEY", "")
        self.api_secret = os.getenv("HUNYUAN_API_SECRET", "")
        self.api_base = os.getenv("HUNYUAN_API_BASE", "https://api.hunyuan.cloud.tencent.com")
        self.model = os.getenv("HUNYUAN_MODEL", "hunyuan-video")
        self._timeout = httpx.Timeout(300.0, connect=10.0)

    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            supports_image_input=False,
            supports_negative_prompt=False,
            supports_seed=False,
            max_duration_seconds=10.0,
            supported_resolutions=[(1280, 720)],
            requires_api_key=True,
        )

    def configured(self) -> bool:
        return bool(self.api_key)

    def _sign(self, body: str, timestamp: int) -> str:
        """TC3-HMAC-SHA256 signature (simplified demo implementation)."""
        message = f"{timestamp}\n{body}"
        secret = self.api_secret or self.api_key
        signature = hmac.new(secret.encode(), message.encode(), hashlib.sha256).hexdigest()
        return signature

    def _headers(self, body: str, timestamp: int) -> dict[str, str]:
        return {
            "Authorization": f"TC3-HMAC-SHA256 Credential={self.api_key}/"
            f"{timestamp}/hunyuan/tc3_request, SignedHeaders=content-type;host, "
            f"Signature={self._sign(body, timestamp)}",
            "Content-Type": "application/json",
        }

    async def ping(self) -> bool:
        return self.configured()

    @with_retry(exceptions=(httpx.TransportError,), attempts=3)
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        if not self.configured():
            raise ConfigurationError("Hunyuan API key not configured (HUNYUAN_API_KEY)")

        payload: dict[str, Any] = {
            "Model": self.model,
            "Prompt": request.prompt,
            "Duration": int(request.duration_seconds),
            "Resolution": f"{request.width}x{request.height}",
        }
        body = __import__("json").dumps(payload)
        timestamp = int(time_mod.time())

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.post(
                    f"{self.api_base}/v1/videos/generations",
                    headers=self._headers(body, timestamp),
                    content=body,
                )
                resp.raise_for_status()
                data = resp.json()
        except httpx.TimeoutException as exc:
            raise GenerationTimeoutError("Hunyuan generation timed out") from exc

        video_url = data.get("video_url") or data.get("url")
        return GenerationResult(
            url=video_url,
            width=request.width,
            height=request.height,
            duration_seconds=request.duration_seconds,
            metadata={"engine": self.engine_id, "raw": data},
        )
