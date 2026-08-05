"""Storage service - local filesystem asset & media persistence."""
from __future__ import annotations

import logging
import shutil
import uuid
from pathlib import Path

from videoforge.config.settings import get_settings
from videoforge.utils.files import ensure_dir, safe_join

logger = logging.getLogger(__name__)


class StorageService:
    """Manages uploads and outputs on the local filesystem."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.upload_dir = ensure_dir(self.settings.upload_dir)
        self.output_dir = ensure_dir(self.settings.output_dir)

    def save_upload(
        self, filename: str, content: bytes, subdir: str = "assets"
    ) -> Path:
        """Persist an uploaded file; returns storage path."""
        safe_name = Path(filename).name
        target_dir = safe_join(self.upload_dir, subdir)
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f"{uuid.uuid4().hex[:12]}_{safe_name}"
        target.write_bytes(content)
        return target

    def save_output(self, filename: str, content: bytes) -> Path:
        target = safe_join(self.output_dir, filename)
        target.write_bytes(content)
        return target

    def public_url(self, storage_path: str | Path) -> str:
        """Map a local storage path to an API media URL."""
        path = Path(storage_path)
        rel = path.resolve().relative_to(self.upload_dir.resolve())
        return f"/media/uploads/{rel.as_posix()}"

    def read_file(self, storage_path: str | Path) -> bytes | None:
        path = Path(storage_path)
        if path.exists() and path.is_file():
            return path.read_bytes()
        return None

    def delete_file(self, storage_path: str | Path) -> None:
        path = Path(storage_path)
        if path.exists():
            path.unlink()

    def move_to_output(self, src: str | Path, filename: str) -> Path:
        src_path = Path(src)
        dest = safe_join(self.output_dir, filename)
        ensure_dir(dest.parent)
        shutil.move(str(src_path), str(dest))
        return dest


__all__ = ["StorageService"]
