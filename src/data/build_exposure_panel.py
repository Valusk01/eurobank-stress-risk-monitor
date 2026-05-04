"""
Build sovereign exposure panels from EBA Transparency Exercise files.

The EBA sovereign exposure file tr_sov.csv is already close to long format.
Each row generally represents one bank, one period, one sovereign country,
one exposure item, and one reported amount.

The output exposure_panel.parquet is designed for later bank-sovereign and
common-exposure network analysis.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.data.build_bank_panel import read_eba_csv
from src.data.validation import (
    ValidationResult,
    check_not_empty,
    require_columns,
    validation_results_to_frame,
)
from src.utils.logging import get_logger

logger = get_logger(__name__)


EBA_SOV_REQUIRED_COLUMNS = [
    "lei_code",
    "nsa",
    "period",
    "item",
    "label",
    "country",
    "amount",
    "sheet",
]


def _parse_eba_period(period: pd.Series) -> pd.Series:
    """
    Parse EBA period values such as 202312 into month-end dates.
    """
    period_text = period.astype(str).str.strip()
    parsed = pd.to_datetime(period_text, format="%Y%m", errors="coerce")
    return parsed + pd.offsets.MonthEnd(0)


def create_exposure_panel(dataframe: pd.DataFrame, *, source_file: str) -> pd.DataFrame:
    """
    Create a clean long-form sovereign exposure table from EBA tr_sov.csv.
    """
    output = pd.DataFrame(
        {
            "source": "European Banking Authority",
            "source_file": source_file,
            "bank_id": dataframe["lei_code"].astype(str).str.strip(),
            "lei_code": dataframe["lei_code"].astype(str).str.strip(),
            "bank_country_code": dataframe["nsa"].astype(str).str.strip(),
            "reference_period": dataframe["period"].astype(str).str.strip(),
            "reference_date": _parse_eba_period(dataframe["period"]),
            "item_code": dataframe["item"].astype(str).str.strip(),
            "item_label": dataframe["label"].astype(str).str.strip(),
            "sovereign_country_code": dataframe["country"].astype(str).str.strip(),
            "accounting_portfolio": dataframe.get("accounting_portfolio", ""),
            "maturity": dataframe.get("maturity", ""),
            "sheet": dataframe["sheet"].astype(str).str.strip(),
            "amount": pd.to_numeric(dataframe["amount"], errors="coerce"),
            "raw_amount": dataframe["amount"],
            "row": dataframe.get("row", ""),
            "column": dataframe.get("column", ""),
            "footnote": dataframe.get("footnote", ""),
        }
    )

    output = output[output["bank_id"] != ""]
    output = output.sort_values(
        [
            "bank_country_code",
            "bank_id",
            "reference_period",
            "sovereign_country_code",
            "item_code",
        ]
    )

    return output.reset_index(drop=True)


def build_exposure_panel(
    *,
    raw_data_dir: Path | None = None,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build long-form sovereign exposure panel from EBA tr_sov.csv.
    """
    settings = get_settings()
    raw_base = raw_data_dir or settings.raw_data_dir
    processed_base = processed_data_dir or settings.processed_data_dir

    input_path = raw_base / "eba" / "transparency_2024" / "tr_sov.csv"

    raw = read_eba_csv(input_path)

    validation_results: list[ValidationResult] = [
        require_columns(raw, EBA_SOV_REQUIRED_COLUMNS, table_name="eba_tr_sov_raw")
    ]

    exposure_panel = create_exposure_panel(raw, source_file=input_path.name)

    validation_results.append(
        check_not_empty(exposure_panel, table_name="exposure_panel")
    )

    processed_base.mkdir(parents=True, exist_ok=True)

    output_path = processed_base / "exposure_panel.parquet"
    validation_path = processed_base / "exposure_panel_validation.parquet"

    exposure_panel.to_parquet(output_path, index=False)
    validation_results_to_frame(validation_results).to_parquet(
        validation_path,
        index=False,
    )

    logger.info(
        "Wrote exposure panel to %s with %s rows",
        output_path,
        len(exposure_panel),
    )

    return exposure_panel


if __name__ == "__main__":
    build_exposure_panel()
