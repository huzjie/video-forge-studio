"""Application settings - single source of truth for runtime configuration.

All settings are read from environment variables prefixed with ``VIDEOFORGE_``
or from a ``.env`` file in the project root. Sensible defaults are provided so
the platform boots with zero configuration (SQLite + mock engine).
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application configuration."""

    model_config = SettingsConfigDict(
        env_prefix="VIDEOFORGE_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Core ---
    app_name: str = "VideoForge Studio"
    app_version: str = "1.0.0"
    env: str = "development"
    debug: bool = True
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 1440
    algorithm: str = "HS256"

    # --- Database ---
    database_url: str = "sqlite:///./data/videoforge.db"

    # --- Redis / Celery ---
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    # --- Storage ---
    output_dir: str = "./data/outputs"
    upload_dir: str = "./data/uploads"
    max_upload_mb: int = 512

    # --- Admin bootstrap ---
    admin_email: str = "admin@videoforge.example.com"
    admin_password: str = "admin12345"

    # --- Engines ---
    engines: str = "mock,minimax_h3,wan,cogvideo,hunyuan,openai_compatible"

    # --- CORS ---
    cors_origins: str = "http://localhost:5173,http://localhost:8080"

    # --- LLM (prompt engineering) ---
    llm_api_key: str = ""
    llm_base_url: str = ""
    llm_model: str = ""

    # --- Evaluation thresholds ---
    eval_threshold_structure: float = 0.7
    eval_threshold_motion: float = 0.6

    # --- Metrics ---
    metrics_enabled: bool = True

    # --- Pagination ---
    default_page_size: int = 20
    max_page_size: int = 100

    # --- Pydantic validation ---
    @field_validator("cors_origins")
    @classmethod
    def _parse_cors(cls, v: str) -> str:
        return v.strip()

    @field_validator("engines")
    @classmethod
    def _parse_engines(cls, v: str) -> str:
        return v.strip()

    # --- Convenience properties ---
    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def engine_list(self) -> List[str]:
        return [e.strip() for e in self.engines.split(",") if e.strip()]

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (fast repeated access)."""
    return Settings()


def clear_settings_cache() -> None:
    """Drop the cached Settings instance (used in tests)."""
    get_settings.cache_clear()


# Module-level singleton for ergonomic imports
settings = get_settings()

__all__ = ["Settings", "get_settings", "clear_settings_cache", "settings"]
