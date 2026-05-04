"""Path utilities for reproducible project directory handling."""

from pathlib import Path


def get_project_root() -> Path:
    """Return the repository root path."""
    return Path(__file__).resolve().parents[2]


def ensure_directory(path: Path) -> Path:
    """Create a directory if it does not already exist and return the path."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def ensure_project_directories() -> list[Path]:
    """Ensure required data and output directories exist."""
    root = get_project_root()
    directories = [
        root / "data" / "raw",
        root / "data" / "interim",
        root / "data" / "processed",
        root / "outputs" / "figures",
        root / "outputs" / "tables",
        root / "outputs" / "reports",
    ]

    for directory in directories:
        ensure_directory(directory)

    return directories
