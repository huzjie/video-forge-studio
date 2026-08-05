"""Script writer - generates structured story scripts for video projects.

Produces a script with scenes, each scene carrying a visual prompt suitable
for feeding into a video generation engine. Uses LLM when available, else a
deterministic template engine.
"""
from __future__ import annotations

import logging
from typing import Any

from videoforge.llm.client import LLMClient, LLMUnavailableError

logger = logging.getLogger(__name__)

GENRE_DIRECTIONS: dict[str, str] = {
    "科技宣传": "科技创新、未来感、企业实力展示",
    "产品广告": "产品卖点、消费场景、品牌调性",
    "品牌故事": "品牌理念、人文温度、情感共鸣",
    "知识科普": "知识点可视化、简洁明了、教学感",
    "城市风光": "城市地标、自然光影、人文气息",
    "赛事集锦": "竞技张力、节奏感、高光时刻",
}


class ScriptWriter:
    """Generate a structured story script (title + scenes)."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    async def generate(
        self,
        topic: str,
        genre: str = "科技宣传",
        duration_seconds: float = 30.0,
        language: str = "zh",
    ) -> dict[str, Any]:
        """Return dict with keys: title, content, scenes."""
        if self.llm.available:
            try:
                return await self._llm_generate(topic, genre, duration_seconds, language)
            except LLMUnavailableError as exc:
                logger.warning("LLM script generation failed, falling back: %s", exc)

        return self._template_generate(topic, genre, duration_seconds, language)

    async def _llm_generate(
        self, topic: str, genre: str, duration: float, language: str
    ) -> dict[str, Any]:
        system = (
            "You are a professional video scriptwriter. Write a short video "
            "script in JSON only. Format: "
            '{"title": "...", "scenes": [{"index": 1, "duration_seconds": 5, '
            '"narration": "...", "visual_prompt": "detailed English video '
            'generation prompt", "visual": "shot description in Chinese"}]} '
            f"Language: {language}. Total duration target: {duration}s."
        )
        raw = await self.llm.complete(
            system,
            f"Topic: {topic}\nGenre: {genre}",
            temperature=0.9,
            max_tokens=4096,
        )
        return self._parse_llm_json(raw, topic, genre)

    def _parse_llm_json(self, raw: str, topic: str, genre: str) -> dict[str, Any]:
        """Best-effort JSON extraction with template fallback."""
        import json
        import re

        match = re.search(r"\{[\s\S]*\}", raw)
        if match:
            try:
                data = json.loads(match.group())
                scenes = data.get("scenes") or []
                if scenes:
                    return {
                        "title": data.get("title", topic),
                        "content": self._scenes_to_text(scenes),
                        "scenes": scenes,
                    }
            except json.JSONDecodeError as exc:
                logger.warning("LLM JSON parse failed: %s", exc)
        return self._template_generate(topic, genre, 30.0, "zh")

    @staticmethod
    def _scenes_to_text(scenes: list[dict[str, Any]]) -> str:
        lines = []
        for scene in scenes:
            lines.append(
                f"[第{scene.get('index', 0)}镜 {scene.get('duration_seconds', 5)}s] "
                f"{scene.get('narration', '')}"
            )
        return "\n".join(lines)

    def _template_generate(
        self, topic: str, genre: str, duration: float, language: str
    ) -> dict[str, Any]:
        """Deterministic offline template script with N scenes."""
        n_scenes = max(2, min(8, int(duration // 5)))
        scene_duration = round(duration / n_scenes, 1)
        direction = GENRE_DIRECTIONS.get(genre, "紧扣主题、节奏明快")

        scenes: list[dict[str, Any]] = []
        for i in range(1, n_scenes + 1):
            if i == 1:
                visual = f"开场：确立主题画面，突出「{topic}」，远景建立氛围"
                vp = f"opening establishing shot of {topic}, {genre} atmosphere, cinematic composition"
            elif i == n_scenes:
                visual = f"收尾：主题升华，品牌/主题标志性画面定格，情感收束"
                vp = f"closing hero shot emphasizing {topic}, cinematic lighting, memorable finale"
            else:
                visual = f"展开：围绕「{topic}」{direction}，中近景细节呈现，节奏递进"
                vp = f"detailed mid shot exploring {topic}, {genre} narrative, dynamic camera movement"

            scenes.append(
                {
                    "index": i,
                    "duration_seconds": scene_duration,
                    "narration": (
                        f"这是关于{topic}的第{i}个画面。"
                        if language == "zh"
                        else f"This is scene {i} about {topic}."
                    ),
                    "visual": visual,
                    "visual_prompt": vp,
                }
            )

        title = f"{topic} · {genre}"
        content = self._scenes_to_text(scenes)
        return {"title": title, "content": content, "scenes": scenes}


__all__ = ["ScriptWriter", "GENRE_DIRECTIONS"]
