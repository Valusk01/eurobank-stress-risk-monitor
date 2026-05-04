"""
Macro-financial stress-testing model.

This module builds a bank-quarter panel and estimates baseline econometric
models linking the credit-quality proxy to bank controls, sovereign exposure
concentration, macro risk, and financial conditions.

The models are designed as transparent public-data baselines:

1. pooled OLS with robust standard errors;
2. entity fixed effects where feasible.

The dependent variable is the EBA-derived `npl_proxy_ratio`. This is not an
official NPL ratio. It is a public-data credit-quality proxy.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd
import statsmodels.api as sm
from linearmodels.panel import PanelOLS

from src.config import get_settings
from src.data.validation import check_not_empty, validation_results_to_frame
from src.models.diagnostics import calculate_vif, coefficient_frame, residual_summary
from src.utils.logging import get_logger

logger = get_logger(__name__)


DEPENDENT_VARIABLE: Final[str] = "npl_proxy_ratio"

POOLED_EXPLANATORY_COLUMNS: Final[list[str]] = [
    "cet1_ratio_transitional",
    "leverage_ratio_transitional",
    "rwa_density",
    "sovereign_hhi",
    "macro_country_risk_score",
    "deposit_facility_rate_lag",
]

FIXED_EFFECTS_EXPLANATORY_COLUMNS: Final[list[str]] = [
    "cet1_ratio_transitional",
    "leverage_ratio_transitional",
    "rwa_density",
    "sovereign_hhi",
    "deposit_facility_rate_lag",
]


def _latest_financial_condition_before_date(
    financial_conditions: pd.DataFrame,
    *,
    indicator_code: str,
    reference_dates: pd.Series,
) -> pd.DataFrame:
    """
    Map each reference date to the latest available financial-condition value.

    The ECB data are daily, while the bank data are quarterly. This function
    takes the latest ECB observation available on or before each bank reference
    date.
    """
    series = financial_conditions[
        financial_conditions["indicator_code"] == indicator_code
    ].copy()

    if series.empty:
        return pd.DataFrame(
            {
                "reference_date": reference_dates.drop_duplicates(),
                indicator_code: pd.NA,
            }
        )

    series["date"] = pd.to_datetime(series["date"], errors="coerce")
    series = series.dropna(subset=["date", "value"]).sort_values("date")
    series = series[["date", "value"]].rename(columns={"value": indicator_code})

    dates = pd.DataFrame(
        {
            "reference_date": pd.to_datetime(
                reference_dates.drop_duplicates(),
                errors="coerce",
            )
        }
    ).dropna()

    dates = dates.sort_values("reference_date")

    mapped = pd.merge_asof(
        dates,
        series,
        left_on="reference_date",
        right_on="date",
        direction="backward",
    )

    return mapped[["reference_date", indicator_code]]


def build_stress_model_panel(
    *,
    processed_data_dir: Path | None = None,
) -> pd.DataFrame:
    """
    Build the econometric modelling panel.

    The panel grain is one row per bank per reference date.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    bank = pd.read_parquet(processed_base / "bank_indicators.parquet")
    credit = pd.read_parquet(processed_base / "credit_quality_indicators.parquet")
    sovereign = pd.read_parquet(processed_base / "sovereign_indicators.parquet")
    macro = pd.read_parquet(processed_base / "macro_indicators.parquet")
    financial_conditions = pd.read_parquet(
        processed_base / "financial_conditions.parquet"
    )

    panel = credit.merge(
        bank[
            [
                "bank_id",
                "reference_date",
                "cet1_ratio_transitional",
                "tier1_ratio_transitional",
                "total_capital_ratio_transitional",
                "leverage_ratio_transitional",
                "total_risk_exposure_amount",
                "leverage_exposure_measure",
                "rwa_density",
            ]
        ],
        on=["bank_id", "reference_date"],
        how="left",
    )

    panel = panel.merge(
        sovereign[
            [
                "bank_id",
                "reference_date",
                "total_sovereign_exposure",
                "top_sovereign_share",
                "sovereign_hhi",
            ]
        ],
        on=["bank_id", "reference_date"],
        how="left",
    )

    panel = panel.merge(
        macro[
            [
                "country_code",
                "real_gdp_growth",
                "unemployment_rate",
                "inflation_rate",
                "house_price_growth",
                "government_debt_to_gdp",
                "macro_country_risk_score",
                "macro_risk_imputed",
            ]
        ],
        on="country_code",
        how="left",
    )

    panel["reference_date"] = pd.to_datetime(panel["reference_date"], errors="coerce")

    mrr = _latest_financial_condition_before_date(
        financial_conditions,
        indicator_code="ecb_main_refinancing_rate",
        reference_dates=panel["reference_date"],
    ).rename(columns={"ecb_main_refinancing_rate": "main_refinancing_rate_lag"})

    dfr = _latest_financial_condition_before_date(
        financial_conditions,
        indicator_code="ecb_deposit_facility_rate",
        reference_dates=panel["reference_date"],
    ).rename(columns={"ecb_deposit_facility_rate": "deposit_facility_rate_lag"})

    panel = panel.merge(mrr, on="reference_date", how="left")
    panel = panel.merge(dfr, on="reference_date", how="left")

    numeric_columns = [
        DEPENDENT_VARIABLE,
        *POOLED_EXPLANATORY_COLUMNS,
        "total_credit_template_amount",
        "nonperforming_proxy_amount",
        "total_risk_exposure_amount",
        "leverage_exposure_measure",
        "total_sovereign_exposure",
    ]

    for column in numeric_columns:
        if column in panel.columns:
            panel[column] = pd.to_numeric(panel[column], errors="coerce")

    panel = panel.replace([np.inf, -np.inf], np.nan)

    output_path = processed_base / "stress_model_panel.parquet"
    validation_path = processed_base / "stress_model_panel_validation.parquet"

    validation = validation_results_to_frame(
        [check_not_empty(panel, table_name="stress_model_panel")]
    )

    panel.to_parquet(output_path, index=False)
    validation.to_parquet(validation_path, index=False)

    logger.info("Wrote stress model panel to %s with %s rows", output_path, len(panel))

    return panel


def _prepare_regression_data(
    panel: pd.DataFrame,
    *,
    explanatory_columns: list[str],
) -> pd.DataFrame:
    """
    Prepare complete-case regression data.
    """
    columns = [
        "bank_id",
        "country_code",
        "reference_date",
        DEPENDENT_VARIABLE,
        *explanatory_columns,
    ]

    existing_columns = [column for column in columns if column in panel.columns]

    model_data = panel[existing_columns].copy()
    model_data = model_data.replace([np.inf, -np.inf], np.nan)
    model_data = model_data.dropna(subset=[DEPENDENT_VARIABLE, *explanatory_columns])

    model_data = model_data.sort_values(["bank_id", "reference_date"])

    return model_data


def estimate_pooled_ols(
    *,
    processed_data_dir: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Estimate pooled OLS with heteroskedasticity-robust standard errors.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    panel_path = processed_base / "stress_model_panel.parquet"

    if panel_path.exists():
        panel = pd.read_parquet(panel_path)
    else:
        panel = build_stress_model_panel(processed_data_dir=processed_base)

    model_data = _prepare_regression_data(
        panel,
        explanatory_columns=POOLED_EXPLANATORY_COLUMNS,
    )

    y = model_data[DEPENDENT_VARIABLE].astype(float)
    x = model_data[POOLED_EXPLANATORY_COLUMNS].astype(float)
    x = sm.add_constant(x, has_constant="add")

    model = sm.OLS(y, x)
    result = model.fit(cov_type="HC3")

    coefficient_table = coefficient_frame(
        variables=list(result.params.index),
        coefficients=result.params,
        standard_errors=result.bse,
        p_values=result.pvalues,
        model_name="pooled_ols_hc3",
    )

    fitted = result.fittedvalues
    residuals = result.resid

    predictions = model_data[
        ["bank_id", "country_code", "reference_date", DEPENDENT_VARIABLE]
    ].copy()
    predictions["model_name"] = "pooled_ols_hc3"
    predictions["fitted_npl_proxy_ratio"] = fitted
    predictions["residual"] = residuals

    residual_stats = residual_summary(residuals)
    vif = calculate_vif(model_data, POOLED_EXPLANATORY_COLUMNS)

    diagnostics = pd.DataFrame(
        [
            {
                "model_name": "pooled_ols_hc3",
                "n_observations": int(result.nobs),
                "r_squared": float(result.rsquared),
                "adjusted_r_squared": float(result.rsquared_adj),
                "dependent_variable": DEPENDENT_VARIABLE,
                **residual_stats,
            }
        ]
    )

    coefficient_table.to_parquet(
        processed_base / "pooled_ols_coefficients.parquet",
        index=False,
    )
    diagnostics.to_parquet(
        processed_base / "pooled_ols_diagnostics.parquet", index=False
    )
    predictions.to_parquet(
        processed_base / "stress_model_predictions.parquet",
        index=False,
    )
    vif.to_parquet(processed_base / "pooled_ols_vif.parquet", index=False)

    logger.info(
        "Estimated pooled OLS with %s observations and R² %.4f",
        int(result.nobs),
        float(result.rsquared),
    )

    return coefficient_table, diagnostics, predictions


def estimate_fixed_effects(
    *,
    processed_data_dir: Path | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Estimate an entity fixed-effects panel model where feasible.

    Macro country risk is excluded because time-invariant country variables are
    absorbed by bank fixed effects in this short panel.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    panel_path = processed_base / "stress_model_panel.parquet"

    if panel_path.exists():
        panel = pd.read_parquet(panel_path)
    else:
        panel = build_stress_model_panel(processed_data_dir=processed_base)

    model_data = _prepare_regression_data(
        panel,
        explanatory_columns=FIXED_EFFECTS_EXPLANATORY_COLUMNS,
    )

    minimum_rows = len(FIXED_EFFECTS_EXPLANATORY_COLUMNS) + 10
    enough_entities = model_data["bank_id"].nunique() > 5
    enough_rows = len(model_data) >= minimum_rows

    if not enough_entities or not enough_rows:
        coefficients = pd.DataFrame(
            columns=[
                "model_name",
                "variable",
                "coefficient",
                "standard_error",
                "p_value",
            ]
        )
        diagnostics = pd.DataFrame(
            [
                {
                    "model_name": "entity_fixed_effects",
                    "n_observations": len(model_data),
                    "r_squared": pd.NA,
                    "dependent_variable": DEPENDENT_VARIABLE,
                    "status": "not_estimated_insufficient_panel_variation",
                }
            ]
        )
    else:
        panel_indexed = model_data.set_index(["bank_id", "reference_date"])
        y = panel_indexed[DEPENDENT_VARIABLE].astype(float)
        x = panel_indexed[FIXED_EFFECTS_EXPLANATORY_COLUMNS].astype(float)

        model = PanelOLS(y, x, entity_effects=True, drop_absorbed=True)
        result = model.fit(cov_type="clustered", cluster_entity=True)

        coefficients = pd.DataFrame(
            {
                "model_name": "entity_fixed_effects_clustered",
                "variable": result.params.index,
                "coefficient": result.params.values,
                "standard_error": result.std_errors.values,
                "p_value": result.pvalues.values,
            }
        )

        diagnostics = pd.DataFrame(
            [
                {
                    "model_name": "entity_fixed_effects_clustered",
                    "n_observations": int(result.nobs),
                    "r_squared": float(result.rsquared),
                    "dependent_variable": DEPENDENT_VARIABLE,
                    "status": "estimated",
                }
            ]
        )

    coefficients.to_parquet(
        processed_base / "fixed_effects_coefficients.parquet",
        index=False,
    )
    diagnostics.to_parquet(
        processed_base / "fixed_effects_diagnostics.parquet",
        index=False,
    )

    logger.info("Finished fixed-effects model step.")

    return coefficients, diagnostics


def build_stress_model_outputs() -> None:
    """
    Build model panel and estimate baseline models.
    """
    build_stress_model_panel()
    estimate_pooled_ols()
    estimate_fixed_effects()


if __name__ == "__main__":
    build_stress_model_outputs()
