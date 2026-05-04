"""Tests for project configuration."""

from pathlib import Path

from src.config import Settings, get_settings


def test_get_settings_returns_settings() -> None:
    """Settings loader should return a Settings instance."""
    settings = get_settings()
    assert isinstance(settings, Settings)


def test_settings_paths_are_paths() -> None:
    """Configured project paths should be pathlib Path objects."""
    settings = get_settings()
    assert isinstance(settings.project_root, Path)
    assert isinstance(settings.raw_data_dir, Path)
    assert isinstance(settings.database_path, Path)


def test_app_title_is_non_empty() -> None:
    """Application title should be configured."""
    settings = get_settings()
    assert settings.app_title
