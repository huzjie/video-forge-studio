"""Celery application configuration.

Broker/backend are read from settings. Queues:
- default: generic housekeeping
- generation: heavy video generation tasks
- evaluation: quality evaluation tasks
- cleanup: scheduled maintenance tasks
"""
from __future__ import annotations

import logging

from celery import Celery

from videoforge.config.settings import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

celery_app = Celery(
    "videoforge",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "videoforge.workers.tasks.generation",
        "videoforge.workers.tasks.evaluation",
        "videoforge.workers.tasks.cleanup",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=1800,
    task_soft_time_limit=1500,
    worker_max_tasks_per_child=50,
    # Fail fast when broker is unreachable so callers can fall back to inline
    # execution instead of blocking on kombu's infinite retry loop.
    broker_connection_retry_on_startup=False,
    broker_connection_max_retries=1,
    broker_connection_timeout=3,
    broker_transport_options={
        "socket_connect_timeout": 2,
        "socket_timeout": 3,
        "max_retries": 1,
    },
    result_backend_transport_options={
        "socket_connect_timeout": 2,
        "socket_timeout": 3,
        "retry_policy": {"max_retries": 1},
    },
    task_publish_retry=False,
    task_routes={
        "videoforge.workers.tasks.generation.run_generation_task": {
            "queue": "generation"
        },
        "videoforge.workers.tasks.generation.evaluate_after_generation": {
            "queue": "evaluation"
        },
        "videoforge.workers.tasks.evaluation.evaluate_video_task": {
            "queue": "evaluation"
        },
        "videoforge.workers.tasks.cleanup.cleanup_stale_jobs": {
            "queue": "cleanup"
        },
        "videoforge.workers.tasks.cleanup.purge_old_videos": {
            "queue": "cleanup"
        },
    },
    beat_schedule={
        "cleanup-stale-jobs": {
            "task": "videoforge.workers.tasks.cleanup.cleanup_stale_jobs",
            "schedule": 1800.0,  # every 30 min
        },
        "purge-old-videos": {
            "task": "videoforge.workers.tasks.cleanup.purge_old_videos",
            "schedule": 86400.0,  # daily
        },
    },
)


__all__ = ["celery_app"]
