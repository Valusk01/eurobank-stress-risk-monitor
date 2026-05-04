"""
Sovereign exposure concentration indicators.

This module derives bank-level concentration measures from the processed EBA
sovereign exposure panel.

Because the EBA sovereign-country field is currently a coded dimension rather
than harmonised ISO country code, this module does not yet calculate domestic
sovereign exposure. It focuses on robust concentration indicators such as HHI
and top-sovereign exposure share.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.data.validation import check_not_empty, validation_results_to_frame
from src.utils.logging import get_logger

logger = get_logger(__name__)


def build_sovereign_indicators(
    *,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build bank-level sovereign exposure concentration indicators.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    exposure_path = processed_base / "exposure_panel.parquet"
    exposure_panel = pd.read_parquet(exposure_path)

    usable = exposure_panel.dropna(subset=["amount"]).copy()
    usable = usable[usable["amount"] > 0]

    grouped_country = (
        usable.groupby(
            [
                "bank_id",
                "lei_code",
                "bank_country_code",
                "reference_date",
                "reference_period",
                "sovereign_country_code",
            ],
            as_index=False,
        )
        .agg(sovereign_exposure_amount=("amount", "sum"))
        .copy()
    )

    totals = (
        grouped_country.groupby(
            ["bank_id", "lei_code", "bank_country_code", "reference_date"],
            as_index=False,
        )
        .agg(
            total_sovereign_exposure=("sovereign_exposure_amount", "sum"),
            number_of_sovereign_counterparties=("sovereign_country_code", "nunique"),
            largest_sovereign_exposure=("sovereign_exposure_amount", "max"),
        )
        .copy()
    )

    shares = grouped_country.merge(
        totals[
            [
                "bank_id",
                "reference_date",
                "total_sovereign_exposure",
            ]
        ],
        on=["bank_id", "reference_date"],
        how="left",
    )

    shares["sovereign_exposure_share"] = shares["sovereign_exposure_amount"] / shares[
        "total_sovereign_exposure"
    ].replace(0, pd.NA)

    hhi = (
        shares.groupby(["bank_id", "reference_date"], as_index=False)
        .agg(sovereign_hhi=("sovereign_exposure_share", lambda x: (x**2).sum()))
        .copy()
    )

    output = totals.merge(hhi, on=["bank_id", "reference_date"], how="left")
    output["top_sovereign_share"] = output["largest_sovereign_exposure"] / output[
        "total_sovereign_exposure"
    ].replace(0, pd.NA)

    output = output.rename(columns={"bank_country_code": "country_code"})

    output["source"] = "European Banking Authority"
    output["indicator_layer"] = "sovereign_exposure_concentration"

    output = output[
        [
            "bank_id",
            "lei_code",
            "country_code",
            "reference_date",
            "total_sovereign_exposure",
            "number_of_sovereign_counterparties",
            "largest_sovereign_exposure",
            "top_sovereign_share",
            "sovereign_hhi",
            "source",
            "indicator_layer",
        ]
    ].sort_values(["country_code", "bank_id", "reference_date"])

    validation = validation_results_to_frame(
        [check_not_empty(output, table_name="sovereign_indicators")]
    )

    output_path = processed_base / "sovereign_indicators.parquet"
    validation_path = processed_base / "sovereign_indicators_validation.parquet"

    output.to_parquet(output_path, index=False)
    validation.to_parquet(validation_path, index=False)

    logger.info(
        "Wrote sovereign indicators to %s with %s rows",
        output_path,
        len(output),
    )

    return output


if __name__ == "__main__":
    build_sovereign_indicators()
