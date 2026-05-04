"""
Build macroeconomic and financial-conditions panels from raw public data.

This module parses:

- Eurostat TSV files into a tidy country-date-indicator panel;
- ECB SDMX-CSV files into a tidy financial-conditions panel.

The output is stored as Parquet files in data/processed/.
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.data.validation import (
    ValidationResult,
    check_not_empty,
    require_file,
    validation_results_to_frame,
)
from src.utils.logging import get_logger

logger = get_logger(__name__)


EUROSTAT_DATASETS: dict[str, dict[str, str]] = {
    "nama_10_gdp": {
        "filename": "nama_10_gdp.tsv",
        "indicator_family": "national_accounts",
    },
    "une_rt_a": {
        "filename": "une_rt_a.tsv",
        "indicator_family": "unemployment",
    },
    "prc_hicp_aind": {
        "filename": "prc_hicp_aind.tsv",
        "indicator_family": "inflation",
    },
    "prc_hpi_a": {
        "filename": "prc_hpi_a.tsv",
        "indicator_family": "house_prices",
    },
    "gov_10dd_edpt1": {
        "filename": "gov_10dd_edpt1.tsv",
        "indicator_family": "government_finance",
    },
}


ECB_SERIES: dict[str, dict[str, str]] = {
    "main_refinancing_rate": {
        "filename": "main_refinancing_rate.csv",
        "indicator_code": "ecb_main_refinancing_rate",
        "indicator_name": "ECB main refinancing operations rate",
    },
    "deposit_facility_rate": {
        "filename": "deposit_facility_rate.csv",
        "indicator_code": "ecb_deposit_facility_rate",
        "indicator_name": "ECB deposit facility rate",
    },
}


def _clean_eurostat_value(value: object) -> float | None:
    """
    Convert a Eurostat TSV cell to float.

    Eurostat TSV values may contain flags after the numeric value, for example
    '123.4 p' or ':'. This function extracts the numeric component and returns
    None when no numeric value is available.
    """
    if pd.isna(value):
        return None

    text = str(value).strip()

    if not text or text == ":":
        return None

    match = re.search(r"[-+]?\d+(?:\.\d+)?", text)

    if match is None:
        return None

    return float(match.group(0))


def _split_eurostat_dimension_column(series_key: str) -> dict[str, str]:
    """
    Split Eurostat's first TSV column into dimension key-value pairs.

    The first column often has a name such as:
    'freq,unit,na_item,geo\\TIME_PERIOD'

    A row value may look like:
    'A,CP_MEUR,B1GQ,DE'

    This function maps dimension names to their row values.
    """
    dimensions_part = series_key.replace("\\TIME_PERIOD", "")
    dimensions = [dimension.strip() for dimension in dimensions_part.split(",")]

    return {dimension: "" for dimension in dimensions}


def read_eurostat_tsv(
    path: Path, *, dataset_code: str, indicator_family: str
) -> pd.DataFrame:
    """
    Read a raw Eurostat TSV file and return a tidy long DataFrame.
    """
    require_file(path)

    logger.info("Reading Eurostat TSV: %s", path)

    raw = pd.read_csv(path, sep="\t", dtype=str)

    if raw.empty:
        return pd.DataFrame()

    first_column = raw.columns[0]
    dimension_names = list(_split_eurostat_dimension_column(first_column).keys())

    time_columns = [column for column in raw.columns[1:] if str(column).strip()]

    long = raw.melt(
        id_vars=[first_column],
        value_vars=time_columns,
        var_name="date",
        value_name="raw_value",
    )

    dimension_values = long[first_column].str.split(",", expand=True)

    for index, dimension_name in enumerate(dimension_names):
        if index < dimension_values.shape[1]:
            long[dimension_name] = dimension_values[index].str.strip()
        else:
            long[dimension_name] = ""

    long["value"] = long["raw_value"].map(_clean_eurostat_value)
    long["date"] = long["date"].astype(str).str.strip()
    long["dataset_code"] = dataset_code
    long["indicator_family"] = indicator_family
    long["source"] = "Eurostat"

    if "geo" in long.columns:
        long["country_code"] = long["geo"]
    else:
        long["country_code"] = ""

    if "freq" in long.columns:
        long["frequency"] = long["freq"]
    else:
        long["frequency"] = ""

    dimension_columns = [column for column in dimension_names if column in long.columns]

    output_columns = [
        "source",
        "dataset_code",
        "indicator_family",
        "country_code",
        "date",
        "frequency",
        "value",
        "raw_value",
        *dimension_columns,
    ]

    output = long[output_columns].copy()
    output = output.dropna(subset=["value"])

    return output.reset_index(drop=True)


def build_country_macro_panel(
    *,
    raw_data_dir: Path | None = None,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build the country macro panel from Eurostat raw TSV files.
    """
    settings = get_settings()
    raw_base = raw_data_dir or settings.raw_data_dir
    processed_base = processed_data_dir or settings.processed_data_dir

    frames: list[pd.DataFrame] = []

    for dataset_code, metadata in EUROSTAT_DATASETS.items():
        path = raw_base / "eurostat" / "macro" / metadata["filename"]
        frame = read_eurostat_tsv(
            path,
            dataset_code=dataset_code,
            indicator_family=metadata["indicator_family"],
        )
        frames.append(frame)

    macro_panel = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    validation_results: list[ValidationResult] = [
        check_not_empty(macro_panel, table_name="macro_panel")
    ]

    processed_base.mkdir(parents=True, exist_ok=True)
    output_path = processed_base / "macro_panel.parquet"
    validation_path = processed_base / "macro_panel_validation.parquet"

    macro_panel.to_parquet(output_path, index=False)
    validation_results_to_frame(validation_results).to_parquet(
        validation_path, index=False
    )

    logger.info("Wrote macro panel to %s with %s rows", output_path, len(macro_panel))

    return macro_panel


def _read_ecb_csv(
    path: Path, *, indicator_code: str, indicator_name: str
) -> pd.DataFrame:
    """
    Read a raw ECB CSV response and return a tidy financial-conditions table.

    The ECB SDMX CSV output can differ depending on response options. This
    function therefore detects likely date and value columns instead of relying
    on a single rigid schema.
    """
    require_file(path)

    raw = pd.read_csv(path)

    if raw.empty:
        return pd.DataFrame()

    normalized_columns = {column.upper(): column for column in raw.columns}

    date_column = (
        normalized_columns.get("TIME_PERIOD")
        or normalized_columns.get("TIME")
        or normalized_columns.get("OBS_TIME")
    )
    value_column = normalized_columns.get("OBS_VALUE") or normalized_columns.get(
        "VALUE"
    )

    if date_column is None or value_column is None:
        msg = (
            f"Cannot identify ECB date/value columns in {path}. "
            f"Available columns: {list(raw.columns)}"
        )
        raise ValueError(msg)

    output = pd.DataFrame(
        {
            "source": "ECB Data Portal",
            "indicator_code": indicator_code,
            "indicator_name": indicator_name,
            "geography_code": "U2",
            "date": pd.to_datetime(raw[date_column], errors="coerce"),
            "value": pd.to_numeric(raw[value_column], errors="coerce"),
            "frequency": "D",
            "source_file": path.name,
        }
    )

    output = output.dropna(subset=["date", "value"])
    return output.reset_index(drop=True)


def build_financial_conditions_panel(
    *,
    raw_data_dir: Path | None = None,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build the financial conditions panel from ECB raw files.
    """
    settings = get_settings()
    raw_base = raw_data_dir or settings.raw_data_dir
    processed_base = processed_data_dir or settings.processed_data_dir

    frames: list[pd.DataFrame] = []

    for metadata in ECB_SERIES.values():
        path = raw_base / "ecb" / "financial_conditions" / metadata["filename"]
        frame = _read_ecb_csv(
            path,
            indicator_code=metadata["indicator_code"],
            indicator_name=metadata["indicator_name"],
        )
        frames.append(frame)

    financial_conditions = (
        pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    )

    validation_results: list[ValidationResult] = [
        check_not_empty(financial_conditions, table_name="financial_conditions")
    ]

    processed_base.mkdir(parents=True, exist_ok=True)
    output_path = processed_base / "financial_conditions.parquet"
    validation_path = processed_base / "financial_conditions_validation.parquet"

    financial_conditions.to_parquet(output_path, index=False)
    validation_results_to_frame(validation_results).to_parquet(
        validation_path, index=False
    )

    logger.info(
        "Wrote financial conditions panel to %s with %s rows",
        output_path,
        len(financial_conditions),
    )

    return financial_conditions


def build_macro_outputs() -> None:
    """
    Build all macro and financial-conditions outputs.
    """
    build_country_macro_panel()
    build_financial_conditions_panel()


if __name__ == "__main__":
    build_macro_outputs()
