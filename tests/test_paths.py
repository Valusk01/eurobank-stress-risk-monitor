"""Tests for path utilities."""

from pathlib import Path

from src.utils.paths import (
    ensure_directory,
    ensure_project_directories,
    get_project_root,
)


def test_get_project_root_contains_pyproject() -> None:
    """Project root detection should identify the repository root."""
    root = get_project_root()
    assert (root / "pyproject.toml").exists()


def test_ensure_directory_creates_directory(tmp_path: Path) -> None:
    """ensure_directory should create a missing directory."""
    target = tmp_path / "new_directory"
    result = ensure_directory(target)

    assert result.exists()
    assert result.is_dir()


def test_ensure_project_directories() -> None:
    """Project directory creation should return existing directories."""
    directories = ensure_project_directories()

    assert directories
    assert all(directory.exists() for directory in directories)
