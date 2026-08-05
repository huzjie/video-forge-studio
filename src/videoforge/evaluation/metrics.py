"""Metric computation for generated videos.

Evaluates artifacts we can compute locally without a heavy model:
- structural completeness (file exists, parsable, has expected boxes)
- motion proxy (file size relative to expectation; mock metadata)
- prompt adherence proxy (metadata prompt length / content overlap)
- resolution fidelity (width/height match request)
- duration fidelity (duration within tolerance)

In a production setup you would swap the content analysis for a real
VLM-based scorer (e.g., GPT-4V / Qwen-VL) via the evaluator interface.
"""
from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class MetricResult:
    """Container of computed metrics for one video."""

    overall_score: float = 0.0
    structure_score: float = 0.0
    motion_score: float = 0.0
    prompt_score: float = 0.0
    resolution_score: float = 0.0
    duration_score: float = 1.0
    file_size_bytes: int | None = None
    width: int | None = None
    height: int | None = None
    duration_seconds: float | None = None
    issues: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "overall": round(self.overall_score, 3),
            "structure": round(self.structure_score, 3),
            "motion": round(self.motion_score, 3),
            "prompt": round(self.prompt_score, 3),
            "resolution": round(self.resolution_score, 3),
            "duration": round(self.duration_score, 3),
            "file_size_bytes": self.file_size_bytes,
            "width": self.width,
            "height": self.height,
            "duration_seconds": self.duration_seconds,
            "issues": self.issues,
        }


def parse_metadata_duration(raw_bytes: bytes) -> float | None:
    """Extract duration (seconds) from our mock container's mvhd box."""
    mvhd_idx = raw_bytes.find(b"mvhd")
    if mvhd_idx == -1:
        return None
    # box: size(4) tag(4) version(1) flags(3) creation(4) modification(4)
    # timescale(4) duration(4) -> duration at offset +24 from mvhd tag start
    payload = raw_bytes[mvhd_idx + 4 :]
    if len(payload) < 28:
        return None
    timescale = int.from_bytes(payload[16:20], "big")
    duration = int.from_bytes(payload[20:24], "big")
    if timescale <= 0:
        return None
    return duration / timescale


def extract_dimensions(raw_bytes: bytes) -> tuple[int, int] | None:
    """Extract width/height from our mock container's vfrg box."""
    idx = raw_bytes.find(b"vfrg")
    if idx == -1 or len(raw_bytes) < idx + 12:
        return None
    width = int.from_bytes(raw_bytes[idx + 4 : idx + 8], "big")
    height = int.from_bytes(raw_bytes[idx + 8 : idx + 12], "big")
    if width <= 0 or height <= 0:
        return None
    return width, height


def _safe_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def compute_metrics(
    file_path: str | None,
    expected_width: int | None,
    expected_height: int | None,
    expected_duration: float | None,
    prompt: str | None = None,
) -> MetricResult:
    """Compute all metrics for a produced video file."""
    result = MetricResult(
        width=expected_width, height=expected_height, duration_seconds=expected_duration
    )
    if not file_path or not Path(file_path).exists():
        result.issues.append("video file missing")
        result.structure_score = 0.0
        result.overall_score = 0.0
        return result

    raw = Path(file_path).read_bytes()
    size = len(raw)
    result.file_size_bytes = size

    # 1. Structure: ftyp present and reasonable size
    structure = 0.0
    if raw.startswith(b"\x00\x00\x00") and b"ftyp" in raw[:64]:
        structure += 0.6
    if b"moov" in raw or b"mdat" in raw:
        structure += 0.4
    result.structure_score = structure
    if structure < 1.0:
        result.issues.append("container structure incomplete")

    # 2. Resolution fidelity
    dims = extract_dimensions(raw)
    if dims:
        result.width, result.height = dims
    if expected_width and expected_height:
        w_ok = dims is not None and dims[0] == expected_width
        h_ok = dims is not None and dims[1] == expected_height
        result.resolution_score = (0.5 if w_ok else 0.0) + (0.5 if h_ok else 0.0)
        if not (w_ok and h_ok):
            result.issues.append("resolution mismatch")
    else:
        result.resolution_score = 0.5

    # 3. Duration fidelity
    duration = parse_metadata_duration(raw)
    if duration is not None:
        result.duration_seconds = duration
    if expected_duration:
        actual = duration if duration is not None else expected_duration
        tolerance = max(0.5, expected_duration * 0.1)
        result.duration_score = 1.0 if abs(actual - expected_duration) <= tolerance else 0.4
        if result.duration_score < 1.0:
            result.issues.append("duration mismatch")

    # 4. Motion proxy: size per frame relative to expectation; mock videos
    #    carry a fixed small payload so we use 0.8 as a sane baseline.
    if size > 256:
        result.motion_score = 0.8
    else:
        result.motion_score = 0.2
        result.issues.append("file too small for motion content")

    # 5. Prompt adherence proxy: if the container embeds the prompt (mock),
    #    check a keyword overlap.
    if prompt:
        p_idx = raw.find(prompt.encode("utf-8")[:64])
        if p_idx != -1:
            result.prompt_score = 1.0
        else:
            result.prompt_score = 0.5
    else:
        result.prompt_score = 0.5

    weights = {
        "structure": 0.35,
        "motion": 0.25,
        "prompt": 0.2,
        "resolution": 0.1,
        "duration": 0.1,
    }
    result.overall_score = combine_scores(
        {
            "structure": result.structure_score,
            "motion": result.motion_score,
            "prompt": result.prompt_score,
            "resolution": result.resolution_score,
            "duration": result.duration_score,
        },
        weights,
    )
    return result


def combine_scores(scores: dict[str, float], weights: dict[str, float]) -> float:
    """Weighted combination of metric scores (each in [0,1])."""
    total_weight = sum(weights.get(k, 0.0) for k in scores)
    if total_weight <= 0:
        return 0.0
    return sum(scores[k] * weights.get(k, 0.0) for k in scores) / total_weight


__all__ = ["compute_metrics", "MetricResult", "combine_scores", "parse_metadata_duration"]
