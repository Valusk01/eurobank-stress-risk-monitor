"""
Build all econometric and scenario-model outputs.
"""

from __future__ import annotations

from src.models.panel_stress_model import build_stress_model_outputs
from src.models.scenario_engine import run_scenario_analysis
from src.models.sensitivity_analysis import run_capital_impact_sensitivity
from src.utils.logging import get_logger

logger = get_logger(__name__)


def build_all_model_outputs() -> None:
    """
    Build all model-layer outputs.
    """
    logger.info("Building stress-testing econometric model outputs.")
    build_stress_model_outputs()

    logger.info("Building scenario analysis outputs.")
    run_scenario_analysis()

    logger.info("Building scenario sensitivity outputs.")
    run_capital_impact_sensitivity()

    logger.info("All model outputs completed.")


if __name__ == "__main__":
    build_all_model_outputs()
