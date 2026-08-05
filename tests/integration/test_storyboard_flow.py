"""Script -> storyboard -> jobs integration test."""
from __future__ import annotations

import pytest

from videoforge.llm.script_writer import ScriptWriter
from videoforge.llm.storyboard import StoryboardGenerator


@pytest.mark.asyncio
async def test_script_to_storyboard_pipeline() -> None:
    writer = ScriptWriter()
    script = await writer.generate("城市交通", duration_seconds=20.0)
    shots = StoryboardGenerator().build(script, engine="mock", base_seed=7)

    assert len(shots) == len(script["scenes"])
    # Each shot is a valid job spec
    for shot in shots:
        assert shot["prompt"]
        assert 0 < shot["duration_seconds"] <= 30
        assert shot["seed"] is not None
        assert shot["engine"] == "mock"
