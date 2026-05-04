"""
Download official public EBA Transparency Exercise files.

This module stores raw EBA files exactly as downloaded. It does not clean,
reshape, or interpret the files. Later modules will implement parsing and
analytical-table construction.
"""

from __future__ import annotations

from pathlib import Path

from src.config import get_settings
from src.data.http_client import DownloadResult, download_file
from src.data.source_registry import APPROVED_SOURCE_FILES, SourceFile
from src.utils.logging import get_logger

logger = get_logger(__name__)


def get_eba_sources() -> tuple[SourceFile, ...]:
    """
    Return approved EBA source files.
    """
    return tuple(
        source
        for source in APPROVED_SOURCE_FILES
        if source.institution == "European Banking Authority"
    )


def download_eba_transparency_files(
    *,
    raw_data_dir: Path | None = None,
    overwrite: bool = False,
) -> list[DownloadResult]:
    """
    Download approved EBA Transparency Exercise raw files.

    Parameters
    ----------
    raw_data_dir:
        Optional raw data directory. Defaults to project settings.
    overwrite:
        Whether to overwrite existing raw files.

    Returns
    -------
    list[DownloadResult]
        Download results and metadata locations.
    """
    settings = get_settings()
    base_dir = raw_data_dir or settings.raw_data_dir

    results: list[DownloadResult] = []

    for source in get_eba_sources():
        output_path = base_dir / source.relative_dir / source.filename

        result = download_file(
            source_id=source.file_id,
            url=source.url,
            output_path=output_path,
            overwrite=overwrite,
        )
        results.append(result)

    logger.info("Downloaded %s EBA files", len(results))
    return results


if __name__ == "__main__":
    download_eba_transparency_files(overwrite=False)
