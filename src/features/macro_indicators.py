"""
Refined country-level macro-risk indicators.

This module creates interpretable country-level macro indicators from the
processed Eurostat macro panel.

The first feature version used broad indicator-family medians. This refined
version tries to select economically meaningful Eurostat dimensions:

- real GDP growth proxy;
- unemployment rate;
- inflation proxy;
- house price growth proxy;
- government debt-to-GDP proxy.

The implementation remains robust to Eurostat dimensional complexity by using
preferred filters where available and transparent fallbacks where necessary.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.data.validation import check_not_empty, validation_results_to_frame
from src.utils.logging import get_logger

logger = get_logger(__name__)


PROJECT_COUNTRIES = {
    # Euro area
    "AT",
    "BE",
    "HR",
    "CY",
    "EE",
    "FI",
    "FR",
    "DE",
    "GR",
    "IE",
    "IT",
    "LV",
    "LT",
    "LU",
    "MT",
    "NL",
    "PT",
    "SK",
    "SI",
    "ES",
    # Other EU / EEA countries covered by EBA public data
    "BG",
    "CZ",
    "DK",
    "HU",
    "IS",
    "LI",
    "NO",
    "PL",
    "RO",
    "SE",
}


EUROSTAT_TO_STANDARD_COUNTRY = {
    "EL": "GR",
}


def _risk_percentile(series: pd.Series, *, higher_is_riskier: bool) -> pd.Series:
    """
    Convert a numeric series into a 0-1 percentile risk score.
    """
    numeric = pd.to_numeric(series, errors="coerce")

    if numeric.notna().sum() <= 1:
        return pd.Series([pd.NA] * len(series), index=series.index, dtype="Float64")

    percentile = numeric.rank(pct=True)

    if higher_is_riskier:
        return percentile

    return 1 - percentile


def _available_column(dataframe: pd.DataFrame, column: str) -> bool:
    """
    Return True if a column exists and has at least one non-null value.
    """
    return column in dataframe.columns and dataframe[column].notna().any()


def _apply_filter_if_possible(
    dataframe: pd.DataFrame,
    *,
    column: str,
    preferred_values: list[str],
) -> pd.DataFrame:
    """
    Apply a preferred categorical filter when the column/value combination exists.

    If the preferred values are not available, return the original DataFrame.
    This makes the transformation robust across Eurostat datasets.
    """
    if column not in dataframe.columns:
        return dataframe

    available_values = set(dataframe[column].dropna().astype(str).unique())
    usable_values = [value for value in preferred_values if value in available_values]

    if not usable_values:
        return dataframe

    return dataframe[dataframe[column].isin(usable_values)].copy()


def _prepare_dataset(
    macro_panel: pd.DataFrame,
    *,
    dataset_code: str,
) -> pd.DataFrame:
    """
    Select one Eurostat dataset and keep euro-area countries with numeric years.
    """
    output = macro_panel[macro_panel["dataset_code"] == dataset_code].copy()

    output["country_code"] = (
        output["country_code"]
        .replace(EUROSTAT_TO_STANDARD_COUNTRY)
        .astype(str)
        .str.strip()
    )

    output = output[
        output["country_code"].isin(PROJECT_COUNTRIES)
        & output["value"].notna()
        & output["date"].notna()
    ].copy()

    output["year"] = pd.to_numeric(output["date"], errors="coerce")
    output = output.dropna(subset=["year"])
    output["year"] = output["year"].astype(int)

    return output


def _latest_value_by_country(
    dataframe: pd.DataFrame,
    *,
    value_column_name: str,
) -> pd.DataFrame:
    """
    Keep the latest value for each country.
    """
    if dataframe.empty:
        return pd.DataFrame(columns=["country_code", value_column_name])

    sorted_frame = dataframe.sort_values(["country_code", "year"])
    latest = sorted_frame.groupby("country_code", as_index=False).tail(1)

    return latest[["country_code", value_column_name]].reset_index(drop=True)


def _build_gdp_growth(macro_panel: pd.DataFrame) -> pd.DataFrame:
    """
    Build real GDP growth proxy from Eurostat national accounts.

    Preferred concept:
    - dataset: nama_10_gdp
    - na_item: B1GQ
    - unit: chain-linked volume where available

    If exact preferred filters are not available, the function falls back to
    the closest available B1GQ series and calculates year-on-year growth.
    """
    data = _prepare_dataset(macro_panel, dataset_code="nama_10_gdp")

    if data.empty:
        return pd.DataFrame(columns=["country_code", "real_gdp_growth"])

    data = _apply_filter_if_possible(
        data,
        column="na_item",
        preferred_values=["B1GQ", "B1G"],
    )

    if _available_column(data, "unit"):
        chain_linked = data[data["unit"].astype(str).str.contains("CLV", na=False)]
        if not chain_linked.empty:
            data = chain_linked.copy()

    yearly = (
        data.groupby(["country_code", "year"], as_index=False)
        .agg(gdp_level=("value", "median"))
        .sort_values(["country_code", "year"])
    )

    yearly["real_gdp_growth"] = (
        yearly.groupby("country_code")["gdp_level"].pct_change() * 100
    )

    return _latest_value_by_country(yearly, value_column_name="real_gdp_growth")


def _build_unemployment_rate(macro_panel: pd.DataFrame) -> pd.DataFrame:
    """
    Build unemployment-rate indicator.
    """
    data = _prepare_dataset(macro_panel, dataset_code="une_rt_a")

    if data.empty:
        return pd.DataFrame(columns=["country_code", "unemployment_rate"])

    data = _apply_filter_if_possible(data, column="sex", preferred_values=["T"])
    data = _apply_filter_if_possible(data, column="age", preferred_values=["Y15-74"])
    data = _apply_filter_if_possible(data, column="unit", preferred_values=["PC_ACT"])

    yearly = (
        data.groupby(["country_code", "year"], as_index=False)
        .agg(unemployment_rate=("value", "median"))
        .sort_values(["country_code", "year"])
    )

    return _latest_value_by_country(yearly, value_column_name="unemployment_rate")


def _build_inflation_rate(macro_panel: pd.DataFrame) -> pd.DataFrame:
    """
    Build inflation proxy from HICP data.

    Preferred approach:
    - use rate-of-change units if available;
    - otherwise compute percentage change from the HICP index.
    """
    data = _prepare_dataset(macro_panel, dataset_code="prc_hicp_aind")

    if data.empty:
        return pd.DataFrame(columns=["country_code", "inflation_rate"])

    data = _apply_filter_if_possible(data, column="coicop", preferred_values=["CP00"])

    if _available_column(data, "unit"):
        rate_data = data[data["unit"].astype(str).str.contains("RCH", na=False)]
        if not rate_data.empty:
            yearly_rate = (
                rate_data.groupby(["country_code", "year"], as_index=False)
                .agg(inflation_rate=("value", "median"))
                .sort_values(["country_code", "year"])
            )
            return _latest_value_by_country(
                yearly_rate,
                value_column_name="inflation_rate",
            )

    yearly_index = (
        data.groupby(["country_code", "year"], as_index=False)
        .agg(hicp_index=("value", "median"))
        .sort_values(["country_code", "year"])
    )

    yearly_index["inflation_rate"] = (
        yearly_index.groupby("country_code")["hicp_index"].pct_change() * 100
    )

    return _latest_value_by_country(yearly_index, value_column_name="inflation_rate")


def _build_house_price_growth(macro_panel: pd.DataFrame) -> pd.DataFrame:
    """
    Build house-price growth proxy.
    """
    data = _prepare_dataset(macro_panel, dataset_code="prc_hpi_a")

    if data.empty:
        return pd.DataFrame(columns=["country_code", "house_price_growth"])

    data = _apply_filter_if_possible(
        data,
        column="purchase",
        preferred_values=["TOTAL", "DW_EXST", "DW_NEW"],
    )

    if _available_column(data, "unit"):
        rate_data = data[data["unit"].astype(str).str.contains("RCH", na=False)]
        if not rate_data.empty:
            yearly_rate = (
                rate_data.groupby(["country_code", "year"], as_index=False)
                .agg(house_price_growth=("value", "median"))
                .sort_values(["country_code", "year"])
            )
            return _latest_value_by_country(
                yearly_rate,
                value_column_name="house_price_growth",
            )

    yearly_index = (
        data.groupby(["country_code", "year"], as_index=False)
        .agg(house_price_index=("value", "median"))
        .sort_values(["country_code", "year"])
    )

    yearly_index["house_price_growth"] = (
        yearly_index.groupby("country_code")["house_price_index"].pct_change() * 100
    )

    return _latest_value_by_country(
        yearly_index,
        value_column_name="house_price_growth",
    )


def _build_government_debt(macro_panel: pd.DataFrame) -> pd.DataFrame:
    """
    Build government debt-to-GDP proxy.

    Preferred concept:
    - dataset: gov_10dd_edpt1
    - unit: PC_GDP where available
    - sector: S13 where available
    """
    data = _prepare_dataset(macro_panel, dataset_code="gov_10dd_edpt1")

    if data.empty:
        return pd.DataFrame(columns=["country_code", "government_debt_to_gdp"])

    data = _apply_filter_if_possible(data, column="unit", preferred_values=["PC_GDP"])
    data = _apply_filter_if_possible(data, column="sector", preferred_values=["S13"])

    if _available_column(data, "na_item"):
        debt_candidates = data[
            data["na_item"].astype(str).str.contains("GD|DEBT", case=False, na=False)
        ]
        if not debt_candidates.empty:
            data = debt_candidates.copy()

    yearly = (
        data.groupby(["country_code", "year"], as_index=False)
        .agg(government_debt_to_gdp=("value", "median"))
        .sort_values(["country_code", "year"])
    )

    return _latest_value_by_country(yearly, value_column_name="government_debt_to_gdp")


def build_macro_indicators(
    *,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build refined country-level macro-risk indicators.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    macro_panel = pd.read_parquet(processed_base / "macro_panel.parquet")

    indicators = pd.DataFrame({"country_code": sorted(PROJECT_COUNTRIES)})

    for frame in [
        _build_gdp_growth(macro_panel),
        _build_unemployment_rate(macro_panel),
        _build_inflation_rate(macro_panel),
        _build_house_price_growth(macro_panel),
        _build_government_debt(macro_panel),
    ]:
        indicators = indicators.merge(frame, on="country_code", how="left")

    indicators["gdp_growth_risk"] = _risk_percentile(
        indicators["real_gdp_growth"],
        higher_is_riskier=False,
    )
    indicators["unemployment_risk"] = _risk_percentile(
        indicators["unemployment_rate"],
        higher_is_riskier=True,
    )
    indicators["inflation_risk"] = _risk_percentile(
        (pd.to_numeric(indicators["inflation_rate"], errors="coerce") - 2).abs(),
        higher_is_riskier=True,
    )
    indicators["house_price_risk"] = _risk_percentile(
        indicators["house_price_growth"],
        higher_is_riskier=False,
    )
    indicators["government_debt_risk"] = _risk_percentile(
        indicators["government_debt_to_gdp"],
        higher_is_riskier=True,
    )

    risk_columns = [
        "gdp_growth_risk",
        "unemployment_risk",
        "inflation_risk",
        "house_price_risk",
        "government_debt_risk",
    ]

    indicators["macro_country_risk_score"] = indicators[risk_columns].mean(
        axis=1,
        skipna=True,
    )

    median_macro_risk = indicators["macro_country_risk_score"].median(skipna=True)

    indicators["macro_country_risk_score_raw"] = indicators["macro_country_risk_score"]

    indicators["macro_risk_imputed"] = indicators["macro_country_risk_score"].isna()

    indicators["macro_country_risk_score"] = indicators[
        "macro_country_risk_score"
    ].fillna(median_macro_risk)

    indicators["macro_risk_imputation_method"] = indicators["macro_risk_imputed"].map(
        {
            True: "sample_median_due_to_missing_country_macro_data",
            False: "observed_from_eurostat_indicators",
        }
    )

    indicators["source"] = "Eurostat"
    indicators["indicator_layer"] = "refined_macro_country_risk"

    output = indicators[
        [
            "country_code",
            "real_gdp_growth",
            "unemployment_rate",
            "inflation_rate",
            "house_price_growth",
            "government_debt_to_gdp",
            *risk_columns,
            "macro_country_risk_score_raw",
            "macro_country_risk_score",
            "macro_risk_imputed",
            "macro_risk_imputation_method",
            "source",
            "indicator_layer",
        ]
    ].sort_values("country_code")

    validation = validation_results_to_frame(
        [check_not_empty(output, table_name="macro_indicators")]
    )

    output_path = processed_base / "macro_indicators.parquet"
    validation_path = processed_base / "macro_indicators_validation.parquet"

    output.to_parquet(output_path, index=False)
    validation.to_parquet(validation_path, index=False)

    logger.info(
        "Wrote refined macro indicators to %s with %s rows",
        output_path,
        len(output),
    )

    return output


if __name__ == "__main__":
    build_macro_indicators()
