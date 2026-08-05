"""Engine registry - discovers and selects engines by id."""
from __future__ import annotations

import logging
from typing import Any

from videoforge.config.settings import get_settings
from videoforge.engines.base import BaseEngine, ConfigurationError

logger = logging.getLogger(__name__)

# Registered engine classes (imported for side-effect registration)
from videoforge.engines.mock import MockEngine  # noqa: E402
from videoforge.engines.minimax_h3 import MiniMaxH3Engine  # noqa: E402
from videoforge.engines.wan import WanEngine  # noqa: E402
from videoforge.engines.cogvideo import CogVideoEngine  # noqa: E402
from videoforge.engines.hunyuan import HunyuanEngine  # noqa: E402
from videoforge.engines.openai_compatible import OpenAICompatibleEngine  # noqa: E402


class EngineRegistry:
    """Holds engine instances and provides selection logic.

    ``enabled_engines`` is read from settings (``VIDEOFORGE_ENGINES``).
    Engine ids not enabled in settings are still registered but not
    selectable by default.
    """

    _classes: dict[str, type[BaseEngine]] = {}

    def __init__(self) -> None:
        self.settings = get_settings()
        self._instances: dict[str, BaseEngine] = {}
        self._enabled: set[str] = set(self.settings.engine_list)
        self._build_instances()

    def _build_instances(self) -> None:
        """Register engine classes (once) and instantiate each engine."""
        if not self._classes:
            for engine_cls in (
                MockEngine,
                MiniMaxH3Engine,
                WanEngine,
                CogVideoEngine,
                HunyuanEngine,
                OpenAICompatibleEngine,
            ):
                self._classes[engine_cls.engine_id] = engine_cls
        if self._instances:
            return
        for engine_id, engine_cls in self._classes.items():
            try:
                self._instances[engine_id] = engine_cls()
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed to instantiate engine %s: %s", engine_id, exc)

    def get(self, engine_id: str) -> BaseEngine:
        """Return engine instance; raise if unknown."""
        engine = self._instances.get(engine_id)
        if engine is None:
            raise ConfigurationError(f"Unknown engine: {engine_id}")
        return engine

    def get_enabled(self, engine_id: str) -> BaseEngine:
        """Return engine instance and verify it is enabled by config."""
        engine = self.get(engine_id)
        if engine_id not in self._enabled:
            raise ConfigurationError(
                f"Engine '{engine_id}' is not enabled in VIDEOFORGE_ENGINES"
            )
        return engine

    def available(self) -> list[BaseEngine]:
        """All registered engines."""
        return list(self._instances.values())

    def enabled(self) -> list[BaseEngine]:
        """Engines that are enabled in configuration."""
        return [e for eid, e in self._instances.items() if eid in self._enabled]

    def configured(self) -> list[BaseEngine]:
        """Enabled engines that also have configuration present."""
        return [e for e in self.enabled() if e.configured()]

    def names(self) -> list[str]:
        return list(self._instances.keys())

    def available_names(self) -> list[str]:
        return [e.engine_id for e in self.available()]

    async def discover_available(self) -> dict[str, bool]:
        """Run discover_available on all instances; return map id->ready."""
        results: dict[str, bool] = {}
        for engine_id, engine in self._instances.items():
            try:
                results[engine_id] = await engine.discover_available()
            except Exception as exc:  # noqa: BLE001
                logger.warning("Engine %s discover failed: %s", engine_id, exc)
                results[engine_id] = False
        return results

    async def health(self) -> list[dict[str, Any]]:
        """Health check for all enabled engines (used by /models/health)."""
        out: list[dict[str, Any]] = []
        for engine in self.enabled():
            entry: dict[str, Any] = {
                "engine": engine.engine_id,
                "configured": engine.configured(),
            }
            if engine.configured():
                try:
                    import time

                    t0 = time.perf_counter()
                    ok = await engine.ping()
                    entry["reachable"] = ok
                    entry["latency_ms"] = int((time.perf_counter() - t0) * 1000)
                except Exception as exc:  # noqa: BLE001
                    entry["reachable"] = False
                    entry["error"] = str(exc)
            out.append(entry)
        return out
