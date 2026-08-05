"""Media-related helpers: resolution validation, aspect ratios."""
from __future__ import annotations

from videoforge.config.constants import SUPPORTED_RESOLUTIONS


def validate_resolution(width: int, height: int) -> tuple[int, int]:
    """Clamp resolution to nearest supported value and return it."""
    if (width, height) in SUPPORTED_RESOLUTIONS:
        return width, height
    # Fallback: pick nearest by area
    best = SUPPORTED_RESOLUTIONS[2]  # 1280x720 default
    best_diff = float("inf")
    for w, h in SUPPORTED_RESOLUTIONS:
        diff = abs(w - width) + abs(h - height)
        if diff < best_diff:
            best_diff = diff
            best = (w, h)
    return best


def aspect_ratio_of(width: int, height: int) -> str:
    """Return human-readable aspect ratio string."""
    import math

    g = math.gcd(width, height)
    return f"{width // g}:{height // g}"


def estimate_bitrate(width: int, height: int, fps: int) -> int:
    """Roughly estimate an appropriate video bitrate (bps) for a resolution."""
    pixels = width * height
    return int(pixels * fps * 0.12)


__all__ = ["validate_resolution", "aspect_ratio_of", "estimate_bitrate"]
