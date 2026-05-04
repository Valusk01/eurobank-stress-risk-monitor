"""
Bank-level indicators derived from EBA public data.

This module creates the first analytical bank indicator layer. It maps selected
EBA Key Metrics item codes into economically meaningful indicators and builds a
conservative credit-quality proxy from the EBA credit-risk template.

The output is not yet a supervisory stress-test model. It is a transparent
public-data indicator layer designed for later vulnerability scoring.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.data.build_bank_panel import read_eba_csv
from src.data.validation import check_not_empty, validation_results_to_frame
from src.utils.logging import get_logger

logger = get_logger(__name__)


KEY_METRIC_ITEM_MAP: dict[str, str] = {
    "2421101": "cet1_capital_transitional",
    "2421103": "tier1_capital_transitional",
    "2421105": "total_capital_transitional",
    "2421107": "total_risk_exposure_amount",
    "2421109": "cet1_ratio_transitional",
    "2421111": "tier1_ratio_transitional",
    "2421113": "total_capital_ratio_transitional",
    "2421115": "leverage_exposure_measure",
    "2421116": "leverage_ratio_transitional",
}


def _latest_rows_by_bank(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Keep the latest reference date for each bank.
    """
    sorted_frame = dataframe.sort_values(["bank_id", "reference_date"])
    return sorted_frame.groupby("bank_id", as_index=False).tail(1)


def build_bank_indicators(
    *,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build bank-level capital, leverage, and RWA indicators from bank_panel.

    Returns
    -------
    pd.DataFrame
        One row per bank per reference date with selected indicators.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    bank_panel_path = processed_base / "bank_panel.parquet"
    banks_path = processed_base / "banks.parquet"

    bank_panel = pd.read_parquet(bank_panel_path)
    banks = pd.read_parquet(banks_path)

    key_metrics = bank_panel[
        (bank_panel["sheet"] == "Key metrics")
        & (bank_panel["item_code"].isin(KEY_METRIC_ITEM_MAP))
    ].copy()

    key_metrics["indicator"] = key_metrics["item_code"].map(KEY_METRIC_ITEM_MAP)

    wide = key_metrics.pivot_table(
        index=["bank_id", "reference_date", "reference_period"],
        columns="indicator",
        values="amount",
        aggfunc="first",
    ).reset_index()

    wide.columns.name = None

    output = wide.merge(
        banks[
            [
                "bank_id",
                "lei_code",
                "country_code",
                "first_observed_date",
                "last_observed_date",
            ]
        ],
        on="bank_id",
        how="left",
    )

    if {
        "total_risk_exposure_amount",
        "leverage_exposure_measure",
    }.issubset(output.columns):
        output["rwa_density"] = output["total_risk_exposure_amount"] / output[
            "leverage_exposure_measure"
        ].replace(0, pd.NA)
    else:
        output["rwa_density"] = pd.NA

    output["source"] = "European Banking Authority"
    output["indicator_layer"] = "bank_indicators"

    ordered_columns = [
        "bank_id",
        "lei_code",
        "country_code",
        "reference_date",
        "reference_period",
        "cet1_capital_transitional",
        "tier1_capital_transitional",
        "total_capital_transitional",
        "total_risk_exposure_amount",
        "cet1_ratio_transitional",
        "tier1_ratio_transitional",
        "total_capital_ratio_transitional",
        "leverage_exposure_measure",
        "leverage_ratio_transitional",
        "rwa_density",
        "first_observed_date",
        "last_observed_date",
        "source",
        "indicator_layer",
    ]

    for column in ordered_columns:
        if column not in output.columns:
            output[column] = pd.NA

    output = output[ordered_columns].sort_values(["country_code", "bank_id"])

    validation = validation_results_to_frame(
        [check_not_empty(output, table_name="bank_indicators")]
    )

    output_path = processed_base / "bank_indicators.parquet"
    validation_path = processed_base / "bank_indicators_validation.parquet"

    output.to_parquet(output_path, index=False)
    validation.to_parquet(validation_path, index=False)

    logger.info("Wrote bank indicators to %s with %s rows", output_path, len(output))

    return output


def _contains_any_keyword(series: pd.Series, keywords: tuple[str, ...]) -> pd.Series:
    """
    Return True when a text series contains any keyword.
    """
    text = series.fillna("").astype(str).str.lower()
    result = pd.Series(False, index=series.index)

    for keyword in keywords:
        result = result | text.str.contains(keyword, regex=False)

    return result


def _build_credit_quality_flags(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Add credit-quality classification flags to EBA credit-risk rows.

    The EBA credit-risk template contains dimensions such as status and
    performance status. We use those dimensions and the item label to identify
    likely non-performing/defaulted rows. This is still a proxy, but it is more
    targeted than the first broad implementation.
    """
    output = dataframe.copy()

    label_text = output.get("label", "").fillna("").astype(str)
    status_text = output.get("status", "").fillna("").astype(str)
    perf_status_text = output.get("perf_status", "").fillna("").astype(str)

    combined_text = label_text + " " + status_text + " " + perf_status_text

    bad_keywords = (
        "non-performing",
        "non performing",
        "npl",
        "npe",
        "default",
        "defaulted",
        "impaired",
        "stage 3",
    )

    performing_keywords = (
        "performing",
        "non-defaulted",
        "non defaulted",
        "stage 1",
        "stage 2",
    )

    output["is_nonperforming_proxy"] = _contains_any_keyword(
        combined_text,
        bad_keywords,
    )

    output["has_performance_dimension"] = (
        output.get("perf_status", "").fillna("").astype(str).str.strip().ne("")
    )

    output["is_performing_proxy"] = (
        _contains_any_keyword(
            combined_text,
            performing_keywords,
        )
        & ~output["is_nonperforming_proxy"]
    )

    return output


def build_credit_quality_indicators(
    *,
    raw_data_dir: Path | None = None,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build refined credit-quality proxy indicators from EBA tr_cre.csv.

    The main output is `npl_proxy_ratio`, defined as the share of positive
    credit-risk template amounts associated with likely non-performing,
    defaulted, impaired, NPL, or NPE rows.

    This remains a public-data proxy. It is not an official supervisory NPL
    ratio.
    """
    settings = get_settings()
    raw_base = raw_data_dir or settings.raw_data_dir
    processed_base = processed_data_dir or settings.processed_data_dir

    input_path = raw_base / "eba" / "transparency_2024" / "tr_cre.csv"
    raw = read_eba_csv(input_path)

    raw["amount_numeric"] = pd.to_numeric(raw["amount"], errors="coerce")
    raw["reference_date"] = pd.to_datetime(
        raw["period"].astype(str),
        format="%Y%m",
        errors="coerce",
    ) + pd.offsets.MonthEnd(0)

    raw = _build_credit_quality_flags(raw)

    usable = raw.dropna(subset=["amount_numeric"]).copy()
    usable = usable[usable["amount_numeric"] > 0]

    grouped_total = (
        usable.groupby(["lei_code", "nsa", "period", "reference_date"], as_index=False)
        .agg(
            total_credit_template_amount=("amount_numeric", "sum"),
            positive_credit_template_rows=("amount_numeric", "size"),
            rows_with_performance_dimension=("has_performance_dimension", "sum"),
        )
        .copy()
    )

    grouped_bad = (
        usable[usable["is_nonperforming_proxy"]]
        .groupby(["lei_code", "period", "reference_date"], as_index=False)
        .agg(
            nonperforming_proxy_amount=("amount_numeric", "sum"),
            nonperforming_proxy_rows=("amount_numeric", "size"),
        )
        .copy()
    )

    output = grouped_total.merge(
        grouped_bad,
        on=["lei_code", "period", "reference_date"],
        how="left",
    )

    output["nonperforming_proxy_amount"] = output["nonperforming_proxy_amount"].fillna(
        0.0
    )
    output["nonperforming_proxy_rows"] = output["nonperforming_proxy_rows"].fillna(0)

    output = output.rename(
        columns={
            "lei_code": "bank_id",
            "nsa": "country_code",
            "period": "reference_period",
        }
    )

    output["lei_code"] = output["bank_id"]

    output["npl_proxy_ratio"] = output["nonperforming_proxy_amount"] / output[
        "total_credit_template_amount"
    ].replace(0, pd.NA)

    output["credit_quality_proxy_confidence"] = output[
        "rows_with_performance_dimension"
    ] / output["positive_credit_template_rows"].replace(0, pd.NA)

    output["proxy_method"] = (
        "Share of positive EBA credit-risk template amounts associated with "
        "non-performing, defaulted, impaired, NPL, NPE, or Stage 3 labels/statuses."
    )

    output["source"] = "European Banking Authority"
    output["indicator_layer"] = "refined_credit_quality_proxy"

    output = output[
        [
            "bank_id",
            "lei_code",
            "country_code",
            "reference_date",
            "reference_period",
            "total_credit_template_amount",
            "nonperforming_proxy_amount",
            "npl_proxy_ratio",
            "positive_credit_template_rows",
            "nonperforming_proxy_rows",
            "rows_with_performance_dimension",
            "credit_quality_proxy_confidence",
            "proxy_method",
            "source",
            "indicator_layer",
        ]
    ].sort_values(["country_code", "bank_id", "reference_date"])

    validation = validation_results_to_frame(
        [check_not_empty(output, table_name="credit_quality_indicators")]
    )

    output_path = processed_base / "credit_quality_indicators.parquet"
    validation_path = processed_base / "credit_quality_indicators_validation.parquet"

    output.to_parquet(output_path, index=False)
    validation.to_parquet(validation_path, index=False)

    logger.info(
        "Wrote refined credit quality indicators to %s with %s rows",
        output_path,
        len(output),
    )

    return output


def build_bank_indicator_outputs() -> None:
    """
    Build all bank-related indicator outputs.
    """
    build_bank_indicators()
    build_credit_quality_indicators()


if __name__ == "__main__":
    build_bank_indicator_outputs()
