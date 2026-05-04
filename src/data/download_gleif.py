"""
Download LEI reference data from the public GLEIF API.

The project uses EBA bank identifiers that are Legal Entity Identifiers (LEIs).
This module maps LEIs to legal entity names using the free public GLEIF API.

GLEIF API documentation:
https://www.gleif.org/en/lei-data/gleif-api
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from src.config import get_settings
from src.utils.logging import get_logger

logger = get_logger(__name__)

GLEIF_API_BASE_URL = "https://api.gleif.org/api/v1/lei-records"


def _extract_lei_record(lei: str, payload: dict[str, Any]) -> dict[str, Any]:
    """
    Extract the fields needed by this project from a GLEIF API response.
    """
    data = payload.get("data")

    if not data:
        return {
            "lei_code": lei,
            "entity_name": "",
            "legal_jurisdiction": "",
            "entity_status": "",
            "registration_status": "",
            "gleif_lookup_success": False,
        }

    attributes = data.get("attributes", {})
    entity = attributes.get("entity", {})
    registration = attributes.get("registration", {})

    legal_name = entity.get("legalName", {})
    legal_name_value = (
        legal_name.get("name", "") if isinstance(legal_name, dict) else ""
    )

    return {
        "lei_code": lei,
        "entity_name": legal_name_value,
        "legal_jurisdiction": entity.get("legalJurisdiction", ""),
        "entity_status": entity.get("status", ""),
        "registration_status": registration.get("status", ""),
        "gleif_lookup_success": True,
    }


def fetch_lei_record(
    lei: str,
    *,
    session: requests.Session | None = None,
    timeout_seconds: int = 30,
) -> dict[str, Any]:
    """
    Fetch one LEI record from the GLEIF API.
    """
    active_session = session or requests.Session()
    url = f"{GLEIF_API_BASE_URL}/{lei}"

    response = active_session.get(url, timeout=timeout_seconds)
    response.raise_for_status()

    payload = response.json()
    return _extract_lei_record(lei, payload)


def build_lei_reference(
    *,
    processed_data_dir: Path | None = None,
    sleep_seconds: float = 0.05,
    overwrite: bool = True,
) -> pd.DataFrame:
    """
    Build LEI reference table for banks in the processed banks table.

    Parameters
    ----------
    processed_data_dir:
        Optional processed data directory.
    sleep_seconds:
        Small pause between API calls.
    overwrite:
        Whether to overwrite an existing LEI reference file.

    Returns
    -------
    pd.DataFrame
        LEI reference data.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    output_path = processed_base / "lei_reference.parquet"

    if output_path.exists() and not overwrite:
        return pd.read_parquet(output_path)

    banks_path = processed_base / "banks.parquet"
    banks = pd.read_parquet(banks_path)

    leis = (
        banks["lei_code"]
        .dropna()
        .astype(str)
        .str.strip()
        .loc[lambda series: series != ""]
        .drop_duplicates()
        .sort_values()
        .tolist()
    )

    session = requests.Session()
    rows: list[dict[str, Any]] = []

    for index, lei in enumerate(leis, start=1):
        try:
            logger.info("Fetching LEI %s/%s: %s", index, len(leis), lei)
            rows.append(fetch_lei_record(lei, session=session))
        except requests.RequestException as exc:
            logger.warning("GLEIF lookup failed for LEI=%s error=%s", lei, exc)
            rows.append(
                {
                    "lei_code": lei,
                    "entity_name": "",
                    "legal_jurisdiction": "",
                    "entity_status": "",
                    "registration_status": "",
                    "gleif_lookup_success": False,
                }
            )

        if sleep_seconds > 0:
            time.sleep(sleep_seconds)

    output = pd.DataFrame(rows)
    output.to_parquet(output_path, index=False)

    logger.info(
        "Wrote LEI reference table to %s with %s rows", output_path, len(output)
    )

    return output


if __name__ == "__main__":
    build_lei_reference()
