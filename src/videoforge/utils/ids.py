"""ID generation and slug helpers."""
from __future__ import annotations

import re
import uuid


def new_job_id() -> str:
    """Generate a compact UUID for jobs (36 chars, url-safe)."""
    return str(uuid.uuid4())


def new_uuid() -> str:
    """Generate a standard UUID string."""
    return str(uuid.uuid4())


def slugify(text: str, max_length: int = 64) -> str:
    """Convert arbitrary text to a URL-safe slug.

    Preserves CJK characters (valid in URLs when percent-encoded); only
    strips ASCII punctuation/whitespace.
    """
    text = text.lower()
    # Keep unicode word chars (\w matches CJK in py3), digits, spaces, hyphens
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"[\s_]+", "-", text).strip("-")
    return text[:max_length].rstrip("-")


def short_id(prefix: str = "vf", length: int = 8) -> str:
    """Generate a short human-friendly identifier."""
    return f"{prefix}_{uuid.uuid4().hex[:length]}"


__all__ = ["new_job_id", "new_uuid", "slugify", "short_id"]
