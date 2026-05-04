"""General helper functions.

This module will contain reusable utility functions that do not belong to a more
specific project module.
"""

from pathlib import Path


def path_exists(path: Path) -> bool:
    """Return True if a path exists."""
    return path.exists()
