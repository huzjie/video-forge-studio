"""Prompt enhancement - turns short user prompts into rich cinematic prompts.

Two strategies:
1. LLM-based: uses the configured LLM to expand the prompt.
2. Rule-based (offline fallback): appends curated style descriptors
   derived from a prompt lexicon; always available.
"""
from __future__ import annotations

import logging
import random

from videoforge.llm.client import LLMClient, LLMUnavailableError

logger = logging.getLogger(__name__)

# Style lexicon: keyword -> cinematic descriptors appended to the prompt.
STYLE_LEXICON: dict[str, list[str]] = {
    "cinematic": [
        "cinematic lighting, volumetric light, anamorphic lens, shallow depth of field",
        "35mm film look, subtle film grain, natural color grading",
        "smooth camera movement, slow dolly shot, focus pull",
    ],
    "advertising": [
        "studio product lighting, crisp highlights, clean gradient background",
        "macro detail shots, high-end commercial aesthetic, premium feel",
        "dynamic motion, sharp focus, vivid saturated colors",
    ],
    "anime": [
        "anime style, cel shading, vibrant colors, detailed linework",
        "dynamic composition, dramatic angles, expressive characters",
    ],
    "documentary": [
        "natural lighting, realistic textures, handheld camera feel",
        "authentic atmosphere, muted color palette, high detail",
    ],
    "fantasy": [
        "epic fantasy atmosphere, magical glow, dramatic sky, ethereal particles",
        "rich world-building details, sweeping establishing shots",
    ],
    "sci-fi": [
        "futuristic sci-fi environment, neon accents, holographic elements",
        "high-tech details, sleek surfaces, dramatic contrast",
    ],
    "horror": [
        "dark moody atmosphere, low-key lighting, deep shadows",
        "tension-building slow zoom, unsettling color grade, fog",
    ],
}

NEGATIVE_LEXICON = (
    "low quality, blurry, distorted, deformed, watermark, text overlay, "
    "jpeg artifacts, ugly, duplicate, mutilated, extra fingers, poorly drawn hands, "
    "out of frame, bad composition, oversaturated, harsh lighting"
)


class PromptEnhancer:
    """Enhances a raw prompt into a production-ready video prompt."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    async def enhance(
        self,
        prompt: str,
        style: str = "cinematic",
        include_negative: bool = True,
    ) -> tuple[str, str]:
        """Return (enhanced_prompt, negative_prompt). Uses LLM when available,
        otherwise applies the rule-based expansion."""
        if self.llm.available:
            try:
                enhanced = await self._llm_expand(prompt, style)
            except LLMUnavailableError as exc:
                logger.warning("LLM enhancement failed, falling back to rules: %s", exc)
                enhanced = self._rule_expand(prompt, style)
        else:
            enhanced = self._rule_expand(prompt, style)

        negative = NEGATIVE_LEXICON if include_negative else ""
        return enhanced, negative

    async def _llm_expand(self, prompt: str, style: str) -> str:
        system = (
            "You are an expert video prompt engineer. Rewrite the user's video "
            "idea into a detailed, vivid, English cinematic video generation "
            "prompt (100-200 words). Include camera movement, lighting, mood, "
            "style and subject details. Output only the prompt text."
        )
        return await self.llm.complete(
            system, f"Style: {style}\nIdea: {prompt}", temperature=0.85
        )

    def _rule_expand(self, prompt: str, style: str) -> str:
        descriptors = STYLE_LEXICON.get(style, STYLE_LEXICON["cinematic"])
        # Pick two descriptors deterministically-random to vary output
        chosen = random.sample(descriptors, min(2, len(descriptors)))
        return f"{prompt.strip()}. {', '.join(chosen)}."


__all__ = ["PromptEnhancer", "STYLE_LEXICON", "NEGATIVE_LEXICON"]
