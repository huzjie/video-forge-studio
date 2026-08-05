"""Engine abstraction layer.

Every video model backend implements :class:`BaseEngine`. Engines expose a
uniform async interface so the orchestration layer (Celery workers, API,
CLI) stays engine-agnostic. The registry discovers engines by convention:
subclasses of BaseEngine registered in ``videoforge.engines``.
"""
from __future__ import annotations

import abc
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from videoforge.config.constants import DEFAULT_DURATION_SECONDS, DEFAULT_HEIGHT, DEFAULT_WIDTH
from videoforge.schemas.job import GenerationParams
from videoforge.utils.ids import new_uuid

logger = logging.getLogger(__name__)


class EngineError(Exception):
    """Base error raised by engines."""


class ConfigurationError(EngineError):
    """Raised when the engine is not properly configured (missing API key)."""


class GenerationTimeoutError(EngineError):
    """Raised when a generation call exceeds the timeout budget."""


class EngineCapabilities:
    """Describes what an engine can do (surfaced via the API)."""

    def __init__(
        self,
        supports_image_input: bool = False,
        supports_video_input: bool = False,
        supports_audio: bool = False,
        max_duration_seconds: float = 60.0,
        min_duration_seconds: float = 1.0,
        supported_resolutions: list[tuple[int, int]] | None = None,
        requires_api_key: bool = True,
        supports_negative_prompt: bool = True,
        supports_seed: bool = True,
    ) -> None:
        self.supports_image_input = supports_image_input
        self.supports_video_input = supports_video_input
        self.supports_audio = supports_audio
        self.max_duration_seconds = max_duration_seconds
        self.min_duration_seconds = min_duration_seconds
        self.supported_resolutions = supported_resolutions or [(1280, 720), (1920, 1080)]
        self.requires_api_key = requires_api_key
        self.supports_negative_prompt = supports_negative_prompt
        self.supports_seed = supports_seed

    def to_dict(self) -> dict[str, Any]:
        return {
            "supports_image_input": self.supports_image_input,
            "supports_video_input": self.supports_video_input,
            "supports_audio": self.supports_audio,
            "max_duration_seconds": self.max_duration_seconds,
            "min_duration_seconds": self.min_duration_seconds,
            "supported_resolutions": self.supported_resolutions,
            "requires_api_key": self.requires_api_key,
            "supports_negative_prompt": self.supports_negative_prompt,
            "supports_seed": self.supports_seed,
        }


@dataclass
class GenerationRequest:
    """Normalized request passed into every engine."""

    prompt: str
    negative_prompt: str | None = None
    width: int = DEFAULT_WIDTH
    height: int = DEFAULT_HEIGHT
    duration_seconds: float = DEFAULT_DURATION_SECONDS
    fps: int = 24
    seed: int | None = None
    guidance_scale: float = 7.0
    steps: int = 30
    reference_image: str | None = None  # path or URL
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_params(cls, prompt: str, negative_prompt: str | None, params: GenerationParams) -> "GenerationRequest":
        return cls(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=params.width,
            height=params.height,
            duration_seconds=params.duration_seconds,
            fps=params.fps,
            seed=params.seed,
            guidance_scale=params.guidance_scale,
            steps=params.steps,
            extra=params.extra or {},
        )


@dataclass
class GenerationResult:
    """Engine output - either a local file path or a remote URL."""

    file_path: str | None = None
    url: str | None = None
    width: int | None = None
    height: int | None = None
    duration_seconds: float | None = None
    size_bytes: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseEngine(abc.ABC):
    """Abstract engine interface. Subclasses set ``engine_id`` and implement
    ``generate``. Configuration is resolved from env via ``configured()``.
    """

    engine_id: str = "base"
    display_name: str = "Base Engine"

    def __init__(self) -> None:
        self._request_id = new_uuid()

    @abc.abstractmethod
    def capabilities(self) -> EngineCapabilities:
        """Return engine capabilities."""

    @abc.abstractmethod
    def configured(self) -> bool:
        """True if engine has required configuration to run."""

    @abc.abstractmethod
    async def generate(self, request: GenerationRequest) -> GenerationResult:
        """Run generation and return a result."""

    async def ping(self) -> bool:
        """Health check - default: engine is reachable if configured."""
        return self.configured()

    async def discover_available(self) -> bool:
        """Called at startup; default delegates to configured()."""
        return self.configured()

    def to_dict(self) -> dict[str, Any]:
        return {
            "engine": self.engine_id,
            "name": self.display_name,
            "configured": self.configured(),
            "capabilities": self.capabilities().to_dict(),
        }
