"""
Sensitivity analysis for scenario stress testing.

This module runs scenario analysis under alternative loss-given-NPL-increase
assumptions.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import get_settings
from src.models.capital_impact import estimate_capital_impact
from src.models.scenario_engine import run_scenario_analysis
from src.utils.logging import get_logger

logger = get_logger(__name__)


DEFAULT_LOSS_GIVEN_NPL_GRID = [0.25, 0.35, 0.45, 0.55, 0.65]


def run_capital_impact_sensitivity(
    *,
    processed_data_dir: Path | None = None,
    loss_given_npl_grid: list[float] | None = None,
) -> pd.DataFrame:
    """
    Run capital-impact sensitivity analysis.

    Parameters
    ----------
    processed_data_dir:
        Optional processed data directory.
    loss_given_npl_grid:
        Alternative loss assumptions.

    Returns
    -------
    pd.DataFrame
        Capital-impact results for each loss assumption.
    """
    settings = get_settings()
    processed_base = processed_data_dir or settings.processed_data_dir
    grid = loss_given_npl_grid or DEFAULT_LOSS_GIVEN_NPL_GRID

    scenario_results_path = processed_base / "scenario_results.parquet"

    if scenario_results_path.exists():
        scenario_results = pd.read_parquet(scenario_results_path)
    else:
        _, scenario_results, _ = run_scenario_analysis(
            processed_data_dir=processed_base,
        )

    frames = []

    for loss_given_npl_increase in grid:
        result = estimate_capital_impact(
            scenario_results,
            loss_given_npl_increase=loss_given_npl_increase,
        )
        result["sensitivity_parameter"] = "loss_given_npl_increase"
        result["sensitivity_value"] = loss_given_npl_increase
        frames.append(result)

    sensitivity = pd.concat(frames, ignore_index=True)

    output_path = processed_base / "scenario_sensitivity_results.parquet"
    sensitivity.to_parquet(output_path, index=False)

    logger.info("Wrote scenario sensitivity results to %s", output_path)

    return sensitivity


if __name__ == "__main__":
    run_capital_impact_sensitivity()
