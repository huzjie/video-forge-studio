"""Filesystem helpers: safe paths, size formatting, atomic writes."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Optional


def ensure_dir(path: str | Path) -> Path:
    """Create directory if missing and return the Path."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def safe_join(base: str | Path, *parts: str) -> Path:
    """Join paths ensuring the result stays within base (no traversal)."""
    base_path = Path(base).resolve()
    target = base_path.joinpath(*parts).resolve()
    if not target.is_relative_to(base_path):
        raise ValueError("Path escapes base directory")
    return target


def human_size(num_bytes: int | None) -> str:
    """Format byte count into a human-readable string."""
    if num_bytes is None:
        return "-"
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0:
            return f"{size:.1f}{unit}"
        size /= 1024.0
    return f"{size:.1f}PB"


def atomic_write(path: str | Path, content: bytes | str) -> Path:
    """Write file atomically via temp file + rename."""
    p = Path(path)
    ensure_dir(p.parent)
    fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=".tmp-")
    try:
        with os.fdopen(fd, "wb") as f:
            data = content.encode("utf-8") if isinstance(content, str) else content
            f.write(data)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return p


def list_files(root: str | Path, pattern: str = "*", recursive: bool = True) -> list[Path]:
    """List files under root matching glob pattern."""
    base = Path(root)
    if recursive:
        return sorted(base.rglob(pattern))
    return sorted(base.glob(pattern))


__all__ = ["ensure_dir", "safe_join", "human_size", "atomic_write", "list_files"]
