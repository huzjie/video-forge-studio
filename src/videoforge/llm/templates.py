"""System prompt templates for LLM modules (kept as loadable assets)."""
from __future__ import annotations

from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "prompts"

_TEMPLATES: dict[str, str] = {}


def load_prompt(name: str) -> str:
    """Load a prompt template from the prompts/ directory (cached)."""
    if name in _TEMPLATES:
        return _TEMPLATES[name]
    path = PROMPTS_DIR / f"{name}.md"
    if path.exists():
        content = path.read_text(encoding="utf-8")
        _TEMPLATES[name] = content
        return content
    return ""


__all__ = ["load_prompt", "PROMPTS_DIR"]
