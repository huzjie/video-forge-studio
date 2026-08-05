"""Prompt enhancer tests (rule-based fallback path)."""
from __future__ import annotations

import pytest

from videoforge.llm.prompt_enhancer import NEGATIVE_LEXICON, PromptEnhancer


@pytest.mark.asyncio
async def test_rule_enhance_no_llm() -> None:
    enhancer = PromptEnhancer()
    enhanced, negative = await enhancer.enhance(
        "a red sports car on a mountain road", style="cinematic"
    )
    assert "red sports car" in enhanced
    assert "cinematic" in enhanced.lower() or "camera" in enhanced.lower()
    assert NEGATIVE_LEXICON in negative


@pytest.mark.asyncio
async def test_rule_enhance_without_negative() -> None:
    enhancer = PromptEnhancer()
    _, negative = await enhancer.enhance("test", include_negative=False)
    assert negative == ""


def test_lexicon_has_known_styles() -> None:
    from videoforge.llm.prompt_enhancer import STYLE_LEXICON

    for style in ("cinematic", "anime", "documentary", "sci-fi", "horror"):
        assert style in STYLE_LEXICON
        assert STYLE_LEXICON[style]
