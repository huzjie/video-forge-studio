"""Storyboard generator tests."""
from __future__ import annotations

from videoforge.llm.storyboard import StoryboardGenerator


def test_storyboard_build() -> None:
    script = {
        "title": "Test",
        "scenes": [
            {"index": 1, "duration_seconds": 5, "visual_prompt": "scene one"},
            {"index": 2, "duration_seconds": 5, "visual_prompt": "scene two"},
            {"index": 3, "duration_seconds": 5, "visual_prompt": "scene three"},
        ],
    }
    shots = StoryboardGenerator().build(script, engine="mock", base_seed=100)
    assert len(shots) == 3
    assert all(s["engine"] == "mock" for s in shots)
    assert all(s["width"] == 1280 for s in shots)
    # Seeds are chained deterministically from base_seed
    assert shots[0]["seed"] == (100 + 0 * 0x9E3779B9) & 0x7FFFFFFF
    assert shots[1]["seed"] == (100 + 1 * 0x9E3779B9) & 0x7FFFFFFF


def test_storyboard_empty_script() -> None:
    shots = StoryboardGenerator().build({})
    assert len(shots) == 1  # fallback single scene
