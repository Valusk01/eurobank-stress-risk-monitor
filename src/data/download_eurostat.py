"""
Download selected public Eurostat datasets.

The first production pipeline uses Eurostat SDMX 3.0 TSV downloads for
macro-financial country-level controls. Files are stored raw and compressed
where Eurostat serves compressed output.

No cleaning or reshaping is performed here.
"""

from __future__ import annotations

from pathlib import Path

from src.config import get_settings
from src.data.http_client import DownloadResult, download_file
from src.data.source_registry import APPROVED_SOURCE_FILES, SourceFile
from src.utils.logging import get_logger

logger = get_logger(__name__)


def get_eurostat_sources() -> tuple[SourceFile, ...]:
    """
    Return approved Eurostat source files.
    """
    return tuple(
        source
        for source in APPROVED_SOURCE_FILES
        if source.institution == "European Commission / Eurostat"
    )


def download_eurostat_macro_files(
    *,
    raw_data_dir: Path | None = None,
    overwrite: bool = False,
) -> list[DownloadResult]:
    """
    Download selected Eurostat macroeconomic datasets.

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

    for source in get_eurostat_sources():
        output_path = base_dir / source.relative_dir / source.filename

        result = download_file(
            source_id=source.file_id,
            url=source.url,
            output_path=output_path,
            overwrite=overwrite,
        )
        results.append(result)

    logger.info("Downloaded %s Eurostat files", len(results))
    return results


if __name__ == "__main__":
    download_eurostat_macro_files(overwrite=False)
