"""Mock engine tests - the offline end-to-end backbone."""
from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from videoforge.engines.base import GenerationRequest
from videoforge.engines.mock import MockEngine
from videoforge.engines.registry import EngineRegistry


@pytest.mark.asyncio
async def test_mock_engine_configured() -> None:
    engine = MockEngine()
    assert engine.configured()
    caps = engine.capabilities()
    assert caps.requires_api_key is False


@pytest.mark.asyncio
async def test_mock_engine_generates_file(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("VIDEOFORGE_OUTPUT_DIR", str(tmp_path))
    engine = MockEngine()
    request = GenerationRequest(prompt="test scene", width=640, height=360, duration_seconds=3.0)
    result = await engine.generate(request)
    assert result.file_path
    path = Path(result.file_path)
    assert path.exists()
    assert path.stat().st_size > 0
    assert result.width == 640
    assert result.height == 360


@pytest.mark.asyncio
async def test_registry_mock_available() -> None:
    registry = EngineRegistry()
    assert "mock" in registry.names()
    engine = registry.get("mock")
    assert engine.engine_id == "mock"


def test_registry_unknown_engine() -> None:
    registry = EngineRegistry()
    from videoforge.engines.base import ConfigurationError

    with pytest.raises(ConfigurationError):
        registry.get("nonexistent_engine")
