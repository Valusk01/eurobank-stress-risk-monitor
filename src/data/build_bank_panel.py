"""
Build bank-level analytical panels from EBA Transparency Exercise files.

This module creates:

- banks.parquet: a bank master table;
- bank_panel.parquet: a long-form bank metric table based on EBA tr_oth.csv.

The EBA Transparency Exercise files are already close to long format. Each row
generally represents one bank, one reference period, one template item, and one
reported amount. Therefore, we should not melt identifier columns into fake
metrics. We preserve the EBA item/label structure and standardise it into a
clean analytical table.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.data.validation import (
    ValidationResult,
    check_not_empty,
    require_columns,
    require_file,
    validation_results_to_frame,
)
from src.utils.logging import get_logger

logger = get_logger(__name__)


EBA_OTH_REQUIRED_COLUMNS = [
    "lei_code",
    "nsa",
    "period",
    "item",
    "label",
    "amount",
    "sheet",
]


def standardize_columns(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Standardise column names to lowercase underscore format.
    """
    output = dataframe.copy()
    output.columns = (
        output.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
        .str.replace("/", "_", regex=False)
    )
    return output


def read_eba_csv(path: Path) -> pd.DataFrame:
    """
    Read an EBA CSV file with conservative dtype handling.
    """
    require_file(path)

    logger.info("Reading EBA CSV: %s", path)

    try:
        dataframe = pd.read_csv(path, dtype=str, low_memory=False)
    except UnicodeDecodeError:
        dataframe = pd.read_csv(path, dtype=str, encoding="latin1", low_memory=False)

    return standardize_columns(dataframe)


def _parse_eba_period(period: pd.Series) -> pd.Series:
    """
    Parse EBA period values such as 202309 into month-end dates.
    """
    period_text = period.astype(str).str.strip()
    parsed = pd.to_datetime(period_text, format="%Y%m", errors="coerce")
    return parsed + pd.offsets.MonthEnd(0)


def create_bank_master(dataframe: pd.DataFrame, *, source_file: str) -> pd.DataFrame:
    """
    Create a bank master table from EBA tr_oth.csv.
    """
    banks = pd.DataFrame(
        {
            "bank_id": dataframe["lei_code"].astype(str).str.strip(),
            "lei_code": dataframe["lei_code"].astype(str).str.strip(),
            "country_code": dataframe["nsa"].astype(str).str.strip(),
            "source": "European Banking Authority",
            "source_file": source_file,
        }
    )

    observed_dates = _parse_eba_period(dataframe["period"])
    banks_with_dates = banks.assign(reference_date=observed_dates)

    grouped = (
        banks_with_dates.groupby(
            ["bank_id", "lei_code", "country_code", "source", "source_file"],
            dropna=False,
        )
        .agg(
            first_observed_date=("reference_date", "min"),
            last_observed_date=("reference_date", "max"),
        )
        .reset_index()
    )

    grouped["bank_name"] = ""

    output = grouped[
        [
            "bank_id",
            "lei_code",
            "bank_name",
            "country_code",
            "source",
            "source_file",
            "first_observed_date",
            "last_observed_date",
        ]
    ].copy()

    return output.sort_values(["country_code", "bank_id"]).reset_index(drop=True)


def create_bank_panel(dataframe: pd.DataFrame, *, source_file: str) -> pd.DataFrame:
    """
    Create a clean long-form bank metric table from EBA tr_oth.csv.
    """
    output = pd.DataFrame(
        {
            "source": "European Banking Authority",
            "source_file": source_file,
            "bank_id": dataframe["lei_code"].astype(str).str.strip(),
            "lei_code": dataframe["lei_code"].astype(str).str.strip(),
            "country_code": dataframe["nsa"].astype(str).str.strip(),
            "reference_period": dataframe["period"].astype(str).str.strip(),
            "reference_date": _parse_eba_period(dataframe["period"]),
            "item_code": dataframe["item"].astype(str).str.strip(),
            "item_label": dataframe["label"].astype(str).str.strip(),
            "sheet": dataframe["sheet"].astype(str).str.strip(),
            "amount": pd.to_numeric(dataframe["amount"], errors="coerce"),
            "raw_amount": dataframe["amount"],
            "row": dataframe.get("row", ""),
            "column": dataframe.get("column", ""),
            "footnote": dataframe.get("footnote", ""),
            "assets_fv": dataframe.get("assets_fv", ""),
            "assets_stages": dataframe.get("assets_stages", ""),
            "exposure": dataframe.get("exposure", ""),
            "financial_instruments": dataframe.get("financial_instruments", ""),
            "fin_end_year": dataframe.get("fin_end_year", ""),
            "n_quarters": dataframe.get("n_quarters", ""),
        }
    )

    output = output[output["bank_id"] != ""]
    output = output.sort_values(
        ["country_code", "bank_id", "reference_period", "sheet", "item_code"]
    )

    return output.reset_index(drop=True)


def build_bank_panel(
    *,
    raw_data_dir: Path | None = None,
    processed_data_dir: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build bank master and bank panel from EBA tr_oth.csv.
    """
    settings = get_settings()
    raw_base = raw_data_dir or settings.raw_data_dir
    processed_base = processed_data_dir or settings.processed_data_dir

    input_path = raw_base / "eba" / "transparency_2024" / "tr_oth.csv"

    raw = read_eba_csv(input_path)

    validation_results: list[ValidationResult] = [
        require_columns(raw, EBA_OTH_REQUIRED_COLUMNS, table_name="eba_tr_oth_raw")
    ]

    banks = create_bank_master(raw, source_file=input_path.name)
    bank_panel = create_bank_panel(raw, source_file=input_path.name)

    validation_results.extend(
        [
            check_not_empty(banks, table_name="banks"),
            check_not_empty(bank_panel, table_name="bank_panel"),
        ]
    )

    processed_base.mkdir(parents=True, exist_ok=True)

    banks_path = processed_base / "banks.parquet"
    bank_panel_path = processed_base / "bank_panel.parquet"
    validation_path = processed_base / "bank_panel_validation.parquet"

    banks.to_parquet(banks_path, index=False)
    bank_panel.to_parquet(bank_panel_path, index=False)
    validation_results_to_frame(validation_results).to_parquet(
        validation_path,
        index=False,
    )

    logger.info("Wrote banks table to %s with %s rows", banks_path, len(banks))
    logger.info(
        "Wrote bank panel to %s with %s rows",
        bank_panel_path,
        len(bank_panel),
    )

    return banks, bank_panel


if __name__ == "__main__":
    build_bank_panel()
