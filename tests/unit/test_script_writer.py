"""Script writer template fallback tests."""
from __future__ import annotations

import pytest

from videoforge.llm.script_writer import ScriptWriter


@pytest.mark.asyncio
async def test_template_script_generation() -> None:
    writer = ScriptWriter()
    result = await writer.generate("未来城市", genre="科技宣传", duration_seconds=30.0)
    assert result["title"] == "未来城市 · 科技宣传"
    assert "scenes" in result
    assert len(result["scenes"]) >= 2
    # Total duration roughly preserved
    total = sum(s["duration_seconds"] for s in result["scenes"])
    assert abs(total - 30.0) < 1.5
    assert result["content"]
    for scene in result["scenes"]:
        assert scene["visual_prompt"]
        assert scene["index"] >= 1


@pytest.mark.asyncio
async def test_template_genre_direction() -> None:
    writer = ScriptWriter()
    result = await writer.generate("产品", genre="产品广告", duration_seconds=10.0)
    assert any("产品" in s["visual"] for s in result["scenes"])
