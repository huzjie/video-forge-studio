"""Storyboard generator - converts a script into per-scene generation jobs
with coherent style parameters (seed chaining for visual continuity)."""
from __future__ import annotations

import logging
import random
from typing import Any

from videoforge.config.constants import (
    DEFAULT_DURATION_SECONDS,
    DEFAULT_HEIGHT,
    DEFAULT_WIDTH,
)

logger = logging.getLogger(__name__)


class StoryboardGenerator:
    """Expands a script into storyboard shots with continuity seeds."""

    def __init__(self) -> None:
        self._rng = random.Random()

    def build(
        self,
        script: dict[str, Any],
        engine: str = "mock",
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
        base_seed: int | None = None,
    ) -> list[dict[str, Any]]:
        """Return a list of generation job specs derived from script scenes.

        Continuity: each scene's seed is derived from the base seed so that
        adjacent scenes share a deterministic link (aids style consistency).
        """
        scenes = script.get("scenes") or []
        if not scenes:
            scenes = [
                {
                    "index": 1,
                    "duration_seconds": DEFAULT_DURATION_SECONDS,
                    "visual_prompt": script.get("title", "generic scene"),
                    "visual": script.get("content", ""),
                }
            ]

        base_seed = base_seed if base_seed is not None else self._rng.randint(0, 2**31)
        shots: list[dict[str, Any]] = []
        for i, scene in enumerate(scenes):
            scene_seed = (base_seed + i * 0x9E3779B9) & 0x7FFFFFFF  # golden-ratio hash
            shots.append(
                {
                    "index": scene.get("index", i + 1),
                    "prompt": scene.get("visual_prompt") or scene.get("visual", ""),
                    "duration_seconds": float(
                        scene.get("duration_seconds", DEFAULT_DURATION_SECONDS)
                    ),
                    "width": width,
                    "height": height,
                    "engine": engine,
                    "seed": scene_seed,
                    "metadata": {
                        "scene": scene.get("index", i + 1),
                        "base_seed": base_seed,
                        "style_key": f"{width}x{height}:{engine}",
                    },
                }
            )
        return shots


__all__ = ["StoryboardGenerator"]
