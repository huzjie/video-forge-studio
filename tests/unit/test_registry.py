"""Engine registry tests."""
from __future__ import annotations

import pytest

from videoforge.engines.base import ConfigurationError
from videoforge.engines.registry import EngineRegistry


def test_all_engines_registered() -> None:
    registry = EngineRegistry()
    names = registry.names()
    for expected in ("mock", "minimax_h3", "wan", "cogvideo", "hunyuan", "openai_compatible"):
        assert expected in names


def test_enabled_respects_settings(monkeypatch) -> None:
    monkeypatch.setenv("VIDEOFORGE_ENGINES", "mock,minimax_h3")
    registry = EngineRegistry()
    enabled = [e.engine_id for e in registry.enabled()]
    assert "mock" in enabled
    assert "minimax_h3" in enabled
    assert "wan" not in enabled


def test_get_enabled_raises_for_disabled(monkeypatch) -> None:
    monkeypatch.setenv("VIDEOFORGE_ENGINES", "mock")
    registry = EngineRegistry()
    with pytest.raises(ConfigurationError):
        registry.get_enabled("wan")


@pytest.mark.asyncio
async def test_discover_available() -> None:
    registry = EngineRegistry()
    results = await registry.discover_available()
    assert "mock" in results
    assert results["mock"] is True


@pytest.mark.asyncio
async def test_health() -> None:
    registry = EngineRegistry()
    health = await registry.health()
    by_name = {h["engine"]: h for h in health}
    assert "mock" in by_name
    assert by_name["mock"]["configured"] is True
