"""Settings & constants tests."""
from __future__ import annotations

from videoforge.config.constants import (
    ALL_ENGINES,
    JOB_STATUS_PENDING,
    JOB_STATUS_SUCCEEDED,
)
from videoforge.config.settings import Settings, get_settings


def test_settings_defaults() -> None:
    settings = Settings()
    assert settings.app_name == "VideoForge Studio"
    assert settings.engine_list, "engine_list should not be empty"


def test_engine_list_parsing() -> None:
    settings = Settings(engines="mock,minimax_h3, wan ")
    assert settings.engine_list == ["mock", "minimax_h3", "wan"]


def test_cors_parsing() -> None:
    settings = Settings(cors_origins="http://a.com, http://b.com")
    assert settings.cors_origin_list == ["http://a.com", "http://b.com"]


def test_get_settings_cached() -> None:
    assert get_settings() is get_settings()


def test_constants() -> None:
    assert JOB_STATUS_PENDING == "pending"
    assert JOB_STATUS_SUCCEEDED == "succeeded"
    assert "mock" in ALL_ENGINES
    assert "minimax_h3" in ALL_ENGINES
