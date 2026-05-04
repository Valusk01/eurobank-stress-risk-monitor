"""
Reusable HTTP download utilities for public data sources.

The functions in this module provide a small, transparent download layer:
retry logic, raw-file storage, logging, and metadata sidecar creation.

This module intentionally does not parse statistical data. Parsing and
cleaning belong to later pipeline modules.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import requests

from src.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class DownloadResult:
    """
    Result returned by a successful raw-data download.
    """

    source_id: str
    url: str
    output_path: Path
    metadata_path: Path
    bytes_written: int
    sha256: str
    downloaded_at_utc: str


def _sha256_file(path: Path) -> str:
    """
    Compute SHA-256 hash for a local file.
    """
    hasher = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            hasher.update(chunk)

    return hasher.hexdigest()


def _write_metadata(
    *,
    output_path: Path,
    source_id: str,
    url: str,
    status_code: int,
    headers: dict[str, Any],
    bytes_written: int,
    sha256: str,
    downloaded_at_utc: str,
) -> Path:
    """
    Write a JSON metadata sidecar next to the raw file.
    """
    metadata_path = output_path.with_suffix(output_path.suffix + ".metadata.json")

    metadata = {
        "source_id": source_id,
        "url": url,
        "status_code": status_code,
        "response_headers": headers,
        "output_path": str(output_path),
        "bytes_written": bytes_written,
        "sha256": sha256,
        "downloaded_at_utc": downloaded_at_utc,
    }

    metadata_path.write_text(
        json.dumps(metadata, indent=2, sort_keys=True), encoding="utf-8"
    )
    return metadata_path


def download_file(
    *,
    source_id: str,
    url: str,
    output_path: Path,
    headers: dict[str, str] | None = None,
    timeout_seconds: int = 120,
    max_retries: int = 3,
    backoff_seconds: float = 2.0,
    overwrite: bool = False,
    session: requests.Session | None = None,
) -> DownloadResult:
    """
    Download a public file or API response to disk.

    Parameters
    ----------
    source_id:
        Internal source identifier from the source registry.
    url:
        Public source URL.
    output_path:
        Destination path for the raw file.
    headers:
        Optional HTTP headers.
    timeout_seconds:
        Request timeout in seconds.
    max_retries:
        Maximum number of attempts.
    backoff_seconds:
        Initial retry backoff. The wait time increases linearly.
    overwrite:
        Whether to overwrite an existing file.
    session:
        Optional requests session, useful for tests.

    Returns
    -------
    DownloadResult
        Download metadata.

    Raises
    ------
    FileExistsError
        If the target file exists and overwrite is False.
    requests.RequestException
        If all download attempts fail.
    """
    if output_path.exists() and not overwrite:
        msg = f"Raw file already exists and overwrite=False: {output_path}"
        raise FileExistsError(msg)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    active_session = session or requests.Session()
    request_headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0 Safari/537.36"
        ),
        "Accept": "*/*",
        **(headers or {}),
    }

    last_error: requests.RequestException | None = None

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(
                "Downloading source_id=%s attempt=%s/%s url=%s",
                source_id,
                attempt,
                max_retries,
                url,
            )

            response = active_session.get(
                url,
                headers=request_headers,
                timeout=timeout_seconds,
                stream=True,
            )
            response.raise_for_status()

            bytes_written = 0
            with output_path.open("wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        file.write(chunk)
                        bytes_written += len(chunk)

            sha256 = _sha256_file(output_path)
            downloaded_at_utc = datetime.now(UTC).isoformat()

            metadata_path = _write_metadata(
                output_path=output_path,
                source_id=source_id,
                url=url,
                status_code=response.status_code,
                headers=dict(response.headers),
                bytes_written=bytes_written,
                sha256=sha256,
                downloaded_at_utc=downloaded_at_utc,
            )

            result = DownloadResult(
                source_id=source_id,
                url=url,
                output_path=output_path,
                metadata_path=metadata_path,
                bytes_written=bytes_written,
                sha256=sha256,
                downloaded_at_utc=downloaded_at_utc,
            )

            logger.info("Downloaded %s bytes to %s", bytes_written, output_path)
            return result

        except requests.RequestException as exc:
            last_error = exc
            logger.warning(
                "Download failed for source_id=%s attempt=%s/%s error=%s",
                source_id,
                attempt,
                max_retries,
                exc,
            )

            if attempt < max_retries:
                time.sleep(backoff_seconds * attempt)

    assert last_error is not None
    raise last_error


def results_to_dicts(results: list[DownloadResult]) -> list[dict[str, Any]]:
    """
    Convert download results to serialisable dictionaries.
    """
    return [
        {
            **asdict(result),
            "output_path": str(result.output_path),
            "metadata_path": str(result.metadata_path),
        }
        for result in results
    ]
