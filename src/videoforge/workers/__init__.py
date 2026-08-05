"""Celery worker package."""
from videoforge.workers.celery_app import celery_app

__all__ = ["celery_app"]
