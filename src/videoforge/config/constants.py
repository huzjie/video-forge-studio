"""Shared constants used across the application."""
from __future__ import annotations

from typing import Final, Set

# --- Job statuses (state machine) ---
JOB_STATUS_PENDING: Final[str] = "pending"
JOB_STATUS_QUEUED: Final[str] = "queued"
JOB_STATUS_RUNNING: Final[str] = "running"
JOB_STATUS_SUCCEEDED: Final[str] = "succeeded"
JOB_STATUS_FAILED: Final[str] = "failed"
JOB_STATUS_CANCELLED: Final[str] = "cancelled"

JOB_TERMINAL_STATES: Final[Set[str]] = {
    JOB_STATUS_SUCCEEDED,
    JOB_STATUS_FAILED,
    JOB_STATUS_CANCELLED,
}

# --- Video statuses ---
VIDEO_STATUS_PENDING: Final[str] = "pending"
VIDEO_STATUS_PROCESSING: Final[str] = "processing"
VIDEO_STATUS_COMPLETED: Final[str] = "completed"
VIDEO_STATUS_FAILED: Final[str] = "failed"

# --- Project statuses ---
PROJECT_STATUS_ACTIVE: Final[str] = "active"
PROJECT_STATUS_ARCHIVED: Final[str] = "archived"

# --- Engine identifiers (canonical, stable across versions) ---
ENGINE_MOCK: Final[str] = "mock"
ENGINE_MINIMAX_H3: Final[str] = "minimax_h3"
ENGINE_WAN: Final[str] = "wan"
ENGINE_COGVIDEO: Final[str] = "cogvideo"
ENGINE_HUNYUAN: Final[str] = "hunyuan"
ENGINE_OPENAI_COMPATIBLE: Final[str] = "openai_compatible"

ALL_ENGINES: Final[tuple[str, ...]] = (
    ENGINE_MOCK,
    ENGINE_MINIMAX_H3,
    ENGINE_WAN,
    ENGINE_COGVIDEO,
    ENGINE_HUNYUAN,
    ENGINE_OPENAI_COMPATIBLE,
)

# --- Celery queue names ---
QUEUE_DEFAULT: Final[str] = "default"
QUEUE_GENERATION: Final[str] = "generation"
QUEUE_EVALUATION: Final[str] = "evaluation"
QUEUE_CLEANUP: Final[str] = "cleanup"

# --- Default generation parameters ---
DEFAULT_WIDTH: Final[int] = 1280
DEFAULT_HEIGHT: Final[int] = 720
DEFAULT_DURATION_SECONDS: Final[float] = 5.0
DEFAULT_FPS: Final[int] = 24

SUPPORTED_RESOLUTIONS: Final[tuple[tuple[int, int], ...]] = (
    (640, 360),
    (854, 480),
    (1280, 720),
    (1920, 1080),
)

# --- Rate limiting (requests per minute per user) ---
RATE_LIMIT_GENERATION: Final[int] = 10
RATE_LIMIT_DEFAULT: Final[int] = 60

# --- Content categories ---
CONTENT_CATEGORIES: Final[tuple[str, ...]] = (
    "advertising",
    "education",
    "entertainment",
    "documentary",
    "product",
    "corporate",
    "social",
)

# --- Aspect ratios ---
ASPECT_RATIOS: Final[dict[str, tuple[int, int]]] = {
    "16:9": (1280, 720),
    "9:16": (720, 1280),
    "1:1": (1024, 1024),
    "4:3": (1024, 768),
}

# --- Metric names for Prometheus ---
METRIC_JOBS_TOTAL: Final[str] = "videoforge_jobs_total"
METRIC_JOBS_SUCCESS: Final[str] = "videoforge_jobs_success_total"
METRIC_JOBS_FAILED: Final[str] = "videoforge_jobs_failed_total"
METRIC_JOBS_DURATION: Final[str] = "videoforge_job_duration_seconds"
METRIC_VIDEOS_TOTAL: Final[str] = "videoforge_videos_total"
