"""
Scenario engine for public-data stress-test simulations.

This module converts econometric model outputs into baseline and adverse
scenario projections.

The scenario engine uses the pooled OLS baseline model from Part 6. It applies
transparent shocks to selected explanatory variables and projects changes in the
credit-quality proxy.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Final

import pandas as pd

from src.config import get_settings
from src.data.validation import check_not_empty, validation_results_to_frame
from src.models.capital_impact import estimate_capital_impact
from src.utils.logging import get_logger

logger = get_logger(__name__)


MODEL_NAME: Final[str] = "pooled_ols_hc3"


@dataclass(frozen=True)
class StressScenario:
    """
    Stress scenario definition.

    Shocks are additive changes to model variables.
    """

    scenario_id: str
    scenario_name: str
    macro_country_risk_score_shock: float
    deposit_facility_rate_lag_shock: float
    rwa_density_shock: float
    sovereign_hhi_shock: float
    cet1_ratio_transitional_shock: float
    leverage_ratio_transitional_shock: float
    description: str


BASELINE_SCENARIO = StressScenario(
    scenario_id="baseline",
    scenario_name="Baseline",
    macro_country_risk_score_shock=0.0,
    deposit_facility_rate_lag_shock=0.0,
    rwa_density_shock=0.0,
    sovereign_hhi_shock=0.0,
    cet1_ratio_transitional_shock=0.0,
    leverage_ratio_transitional_shock=0.0,
    description="No additional stress shock. Uses observed latest model inputs.",
)


ADVERSE_SCENARIO = StressScenario(
    scenario_id="adverse",
    scenario_name="Adverse macro-financial scenario",
    macro_country_risk_score_shock=0.15,
    deposit_facility_rate_lag_shock=1.0,
    rwa_density_shock=0.05,
    sovereign_hhi_shock=0.05,
    cet1_ratio_transitional_shock=-0.01,
    leverage_ratio_transitional_shock=-0.005,
    description=(
        "Illustrative adverse scenario: higher macro risk, tighter policy-rate "
        "environment, higher RWA density, more concentrated sovereign exposure, "
        "and weaker capital/leverage ratios."
    ),
)


SEVERE_ADVERSE_SCENARIO = StressScenario(
    scenario_id="severe_adverse",
    scenario_name="Severe adverse macro-financial scenario",
    macro_country_risk_score_shock=0.25,
    deposit_facility_rate_lag_shock=2.0,
    rwa_density_shock=0.10,
    sovereign_hhi_shock=0.10,
    cet1_ratio_transitional_shock=-0.02,
    leverage_ratio_transitional_shock=-0.01,
    description=(
        "Illustrative severe adverse scenario with stronger macro-financial and "
        "balance-sheet shocks."
    ),
)


DEFAULT_SCENARIOS: Final[tuple[StressScenario, ...]] = (
    BASELINE_SCENARIO,
    ADVERSE_SCENARIO,
    SEVERE_ADVERSE_SCENARIO,
)


MODEL_VARIABLES: Final[list[str]] = [
    "const",
    "cet1_ratio_transitional",
    "leverage_ratio_transitional",
    "rwa_density",
    "sovereign_hhi",
    "macro_country_risk_score",
    "deposit_facility_rate_lag",
]


def scenario_definitions_to_frame(
    scenarios: tuple[StressScenario, ...] = DEFAULT_SCENARIOS,
) -> pd.DataFrame:
    """
    Convert scenario definitions to a DataFrame.
    """
    return pd.DataFrame(
        [
            {
                "scenario_id": scenario.scenario_id,
                "scenario_name": scenario.scenario_name,
                "macro_country_risk_score_shock": (
                    scenario.macro_country_risk_score_shock
                ),
                "deposit_facility_rate_lag_shock": (
                    scenario.deposit_facility_rate_lag_shock
                ),
                "rwa_density_shock": scenario.rwa_density_shock,
                "sovereign_hhi_shock": scenario.sovereign_hhi_shock,
                "cet1_ratio_transitional_shock": (
                    scenario.cet1_ratio_transitional_shock
                ),
                "leverage_ratio_transitional_shock": (
                    scenario.leverage_ratio_transitional_shock
                ),
                "description": scenario.description,
            }
            for scenario in scenarios
        ]
    )


def _load_coefficients(processed_data_dir: Path) -> dict[str, float]:
    """
    Load pooled OLS coefficients into a dictionary.
    """
    coefficients = pd.read_parquet(
        processed_data_dir / "pooled_ols_coefficients.parquet"
    )
    selected = coefficients[coefficients["model_name"] == MODEL_NAME]

    return dict(zip(selected["variable"], selected["coefficient"], strict=False))


def _latest_model_panel(processed_data_dir: Path) -> pd.DataFrame:
    """
    Load latest available row for each bank from the stress model panel.
    """
    panel = pd.read_parquet(processed_data_dir / "stress_model_panel.parquet")
    panel["reference_date"] = pd.to_datetime(panel["reference_date"], errors="coerce")

    latest = (
        panel.sort_values(["bank_id", "reference_date"])
        .groupby("bank_id", as_index=False)
        .tail(1)
        .reset_index(drop=True)
    )

    return latest


def _predict_npl_proxy_ratio(
    dataframe: pd.DataFrame,
    *,
    coefficients: dict[str, float],
) -> pd.Series:
    """
    Predict NPL proxy ratio using pooled OLS coefficients.
    """
    prediction = pd.Series(
        coefficients.get("const", 0.0),
        index=dataframe.index,
        dtype="float64",
    )

    for variable in MODEL_VARIABLES:
        if variable == "const":
            continue

        if variable not in dataframe.columns:
            continue

        prediction = prediction + (
            pd.to_numeric(dataframe[variable], errors="coerce").fillna(0.0)
            * coefficients.get(variable, 0.0)
        )

    return prediction.clip(lower=0)


def _apply_scenario_shocks(
    baseline: pd.DataFrame,
    *,
    scenario: StressScenario,
) -> pd.DataFrame:
    """
    Apply scenario shocks to model variables.
    """
    shocked = baseline.copy()

    shocked["macro_country_risk_score"] = (
        shocked["macro_country_risk_score"] + scenario.macro_country_risk_score_shock
    ).clip(lower=0, upper=1)

    shocked["deposit_facility_rate_lag"] = (
        shocked["deposit_facility_rate_lag"] + scenario.deposit_facility_rate_lag_shock
    )

    shocked["rwa_density"] = (shocked["rwa_density"] + scenario.rwa_density_shock).clip(
        lower=0
    )

    shocked["sovereign_hhi"] = (
        shocked["sovereign_hhi"] + scenario.sovereign_hhi_shock
    ).clip(lower=0, upper=1)

    shocked["cet1_ratio_transitional"] = (
        shocked["cet1_ratio_transitional"] + scenario.cet1_ratio_transitional_shock
    ).clip(lower=0)

    shocked["leverage_ratio_transitional"] = (
        shocked["leverage_ratio_transitional"]
        + scenario.leverage_ratio_transitional_shock
    ).clip(lower=0)

    return shocked


def run_scenario_analysis(
    *,
    processed_data_dir: Path | None = None,
    scenarios: tuple[StressScenario, ...] = DEFAULT_SCENARIOS,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Run baseline and adverse scenario analysis.

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]
        Scenario definitions, raw scenario results, capital-impact results.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir

    coefficients = _load_coefficients(processed_base)
    baseline_panel = _latest_model_panel(processed_base)

    baseline_panel["baseline_npl_proxy_ratio"] = baseline_panel["npl_proxy_ratio"]
    baseline_panel["model_baseline_npl_proxy_ratio"] = _predict_npl_proxy_ratio(
        baseline_panel,
        coefficients=coefficients,
    )

    scenario_frames: list[pd.DataFrame] = []

    for scenario in scenarios:
        shocked = _apply_scenario_shocks(baseline_panel, scenario=scenario)

        if scenario.scenario_id == "baseline":
            shocked["projected_npl_proxy_ratio"] = shocked["baseline_npl_proxy_ratio"]
        else:
            shocked_prediction = _predict_npl_proxy_ratio(
                shocked,
                coefficients=coefficients,
            )

            baseline_prediction = shocked["model_baseline_npl_proxy_ratio"]

            model_implied_delta = shocked_prediction - baseline_prediction

            shocked["projected_npl_proxy_ratio"] = (
                shocked["baseline_npl_proxy_ratio"] + model_implied_delta
            ).clip(lower=0)

        shocked["scenario_id"] = scenario.scenario_id
        shocked["scenario_name"] = scenario.scenario_name

        scenario_frames.append(shocked)

    scenario_results = pd.concat(scenario_frames, ignore_index=True)

    scenario_results["model_implied_npl_delta"] = (
        scenario_results["projected_npl_proxy_ratio"]
        - scenario_results["model_baseline_npl_proxy_ratio"]
    )

    scenario_results["projected_npl_proxy_ratio"] = scenario_results[
        "projected_npl_proxy_ratio"
    ].clip(lower=0)

    scenario_definitions = scenario_definitions_to_frame(scenarios)

    capital_results = estimate_capital_impact(scenario_results)

    scenario_definitions_path = processed_base / "stress_scenarios.parquet"
    scenario_results_path = processed_base / "scenario_results.parquet"
    capital_results_path = processed_base / "capital_impact_results.parquet"

    scenario_definitions.to_parquet(scenario_definitions_path, index=False)
    scenario_results.to_parquet(scenario_results_path, index=False)
    capital_results.to_parquet(capital_results_path, index=False)

    validation = validation_results_to_frame(
        [check_not_empty(capital_results, table_name="capital_impact_results")]
    )
    validation.to_parquet(
        processed_base / "capital_impact_results_validation.parquet",
        index=False,
    )

    logger.info("Wrote scenario definitions to %s", scenario_definitions_path)
    logger.info("Wrote scenario results to %s", scenario_results_path)
    logger.info("Wrote capital impact results to %s", capital_results_path)

    return scenario_definitions, scenario_results, capital_results


if __name__ == "__main__":
    run_scenario_analysis()
