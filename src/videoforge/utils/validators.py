"""Input validators for prompts and file types."""
from __future__ import annotations

import re

from videoforge.config.constants import CONTENT_CATEGORIES


def validate_prompt(prompt: str, max_length: int = 8000) -> str:
    """Validate and normalize a prompt string."""
    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty")
    prompt = prompt.strip()
    if len(prompt) > max_length:
        raise ValueError(f"Prompt exceeds max length {max_length}")
    return prompt


def validate_email(email: str) -> str:
    """Basic email format validation."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        raise ValueError("Invalid email format")
    return email


def validate_category(category: str) -> str:
    """Validate content category."""
    if category not in CONTENT_CATEGORIES:
        raise ValueError(
            f"Invalid category '{category}'. Allowed: {', '.join(CONTENT_CATEGORIES)}"
        )
    return category


ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov", ".mkv"}


def validate_filename(filename: str) -> str:
    """Validate uploaded filename; raise on unsafe paths."""
    name = filename.strip()
    if not name:
        raise ValueError("Empty filename")
    if any(ch in name for ch in ('/', '\\', '\x00')):
        raise ValueError("Unsafe filename")
    if name.startswith("."):
        raise ValueError("Hidden files not allowed")
    return name


__all__ = [
    "validate_prompt",
    "validate_email",
    "validate_category",
    "validate_filename",
    "ALLOWED_IMAGE_EXTENSIONS",
    "ALLOWED_VIDEO_EXTENSIONS",
]
