"""Minimal OpenAI-compatible LLM client used for prompt enhancement and
script writing. Falls back gracefully (template-only) when no key is set."""
from __future__ import annotations

import logging
import os
from typing import Any

import httpx

from videoforge.utils.retry import with_retry

logger = logging.getLogger(__name__)


class LLMUnavailableError(RuntimeError):
    """Raised when LLM is not configured or unreachable."""


class LLMClient:
    """Async OpenAI-compatible chat completions client (subset)."""

    def __init__(self) -> None:
        self.api_key = os.getenv("VIDEOFORGE_LLM_API_KEY", "")
        self.base_url = os.getenv("VIDEOFORGE_LLM_BASE_URL", "")
        self.model = os.getenv("VIDEOFORGE_LLM_MODEL", "")
        self._timeout = httpx.Timeout(120.0, connect=10.0)

    @property
    def available(self) -> bool:
        return bool(self.api_key and self.base_url and self.model)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    @with_retry(exceptions=(httpx.TransportError, httpx.HTTPStatusError), attempts=2)
    async def chat(self, messages: list[dict[str, str]], **kwargs: Any) -> str:
        """Send a chat completion request; return assistant text."""
        if not self.available:
            raise LLMUnavailableError("LLM not configured")

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.8),
            "max_tokens": kwargs.get("max_tokens", 2048),
        }
        url = f"{self.base_url.rstrip('/')}/chat/completions"

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(url, headers=self._headers(), json=payload)
            resp.raise_for_status()
            data = resp.json()

        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, AttributeError) as exc:
            raise LLMUnavailableError(f"Unexpected LLM response shape: {exc}") from exc

    async def complete(self, system: str, user: str, **kwargs: Any) -> str:
        """Convenience wrapper for a single-turn completion."""
        return await self.chat(
            [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            **kwargs,
        )


__all__ = ["LLMClient", "LLMUnavailableError"]
