"""
Download selected official ECB Data Portal series.

The ECB Data Portal exposes statistical data through an SDMX REST API.
This module downloads selected raw financial-conditions series for later
processing.

No transformation is performed here.
"""

from __future__ import annotations

from pathlib import Path

from src.config import get_settings
from src.data.http_client import DownloadResult, download_file
from src.data.source_registry import APPROVED_SOURCE_FILES, SourceFile
from src.utils.logging import get_logger

logger = get_logger(__name__)


ECB_SDMX_CSV_HEADERS = {
    "Accept": "text/csv",
}


def get_ecb_sources() -> tuple[SourceFile, ...]:
    """
    Return approved ECB source files.
    """
    return tuple(
        source
        for source in APPROVED_SOURCE_FILES
        if source.institution == "European Central Bank"
    )


def download_ecb_financial_conditions(
    *,
    raw_data_dir: Path | None = None,
    overwrite: bool = False,
) -> list[DownloadResult]:
    """
    Download selected ECB financial-conditions series.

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

    for source in get_ecb_sources():
        output_path = base_dir / source.relative_dir / source.filename

        result = download_file(
            source_id=source.file_id,
            url=source.url,
            output_path=output_path,
            headers=ECB_SDMX_CSV_HEADERS,
            overwrite=overwrite,
        )
        results.append(result)

    logger.info("Downloaded %s ECB files", len(results))
    return results


if __name__ == "__main__":
    download_ecb_financial_conditions(overwrite=False)
