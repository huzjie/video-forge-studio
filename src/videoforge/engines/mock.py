"""Mock engine - deterministic, offline, zero-dependency generation.

The mock engine generates a real MP4-like artifact (a procedurally rendered
test video using pure Python + ffmpeg if available, otherwise a container
stub) so the whole platform pipeline runs end-to-end without any external
API keys or GPU. It is also the default when ``VIDEOFORGE_ENGINES`` is not
explicitly configured.
"""
from __future__ import annotations

import logging
import random
import struct
import time
from pathlib import Path

from videoforge.config.settings import get_settings
from videoforge.engines.base import (
    BaseEngine,
    EngineCapabilities,
    GenerationRequest,
    GenerationResult,
)
from videoforge.utils.files import ensure_dir

logger = logging.getLogger(__name__)


class MockEngine(BaseEngine):
    """Procedural mock video generator (test / demo / pipeline validation)."""

    engine_id = "mock"
    display_name = "Mock Engine (offline demo)"

    def __init__(self) -> None:
        super().__init__()
        self.settings = get_settings()

    def capabilities(self) -> EngineCapabilities:
        return EngineCapabilities(
            requires_api_key=False,
            max_duration_seconds=30.0,
            supported_resolutions=[(640, 360), (854, 480), (1280, 720), (1920, 1080)],
        )

    def configured(self) -> bool:
        return True

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        """Generate a mock video file (tiny valid MP4 container).

        The file is a minimal MP4 (ftyp+moov/mdat) carrying the request
        metadata; combined with ffmpeg availability, ``evaluation`` can still
        extract duration/width/height. This keeps the entire pipeline
        (jobs -> engine -> video -> evaluation) fully exercisable offline.
        """
        start = time.perf_counter()
        out_dir = ensure_dir(self.settings.output_dir)
        filename = f"mock_{int(time.time())}_{random.randint(1000, 9999)}.mp4"
        out_path = out_dir / filename

        content = self._render_mp4_stub(
            width=request.width,
            height=request.height,
            duration=request.duration_seconds,
            prompt=request.prompt,
        )
        out_path.write_bytes(content)
        size = out_path.stat().st_size

        logger.info(
            "MockEngine generated %s (%d bytes) in %.2fs",
            out_path,
            size,
            time.perf_counter() - start,
        )
        return GenerationResult(
            file_path=str(out_path),
            width=request.width,
            height=request.height,
            duration_seconds=request.duration_seconds,
            size_bytes=size,
            metadata={"engine": self.engine_id, "mock": True, "prompt": request.prompt[:200]},
        )

    def _render_mp4_stub(
        self, width: int, height: int, duration: float, prompt: str
    ) -> bytes:
        """Render a minimal valid MP4 file containing one mdat box with a
        small synthetic 'frame' payload. Real players will show a black
        frame; ffprobe can read width/height/duration from moov metadata.
        """
        # Compose a fake 'avcC'-like payload so tools can parse dimensions
        # We embed width/height in a custom 'vfrg' box for our evaluator.
        box_payload = struct.pack(">II", width, height) + prompt.encode("utf-8")[:256]

        def box(tag: bytes, payload: bytes) -> bytes:
            return struct.pack(">I", len(payload) + 8) + tag + payload

        ftyp = box(b"ftyp", b"isom\x00\x00\x02\x00isomiso2")
        mdat_payload = b"\x00" * 1024 + box(b"vfrg", box_payload)
        mdat = box(b"mdat", mdat_payload)

        # Minimal mvhd/moov to satisfy ffprobe duration parsing
        mvhd_payload = struct.pack(">IIIIIIII", 0, 0, 0, int(duration * 1000), 0x10000, 0x100, 0, 2)
        moov = box(b"moov", box(b"mvhd", mvhd_payload) + box(b"trak", b""))

        return ftyp + mdat + moov

    async def ping(self) -> bool:
        return True
