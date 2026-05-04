import pandas as pd
import pytest
from src.models.capital_impact import estimate_capital_impact
from src.models.scenario_engine import (
    ADVERSE_SCENARIO,
    BASELINE_SCENARIO,
    scenario_definitions_to_frame,
)


def test_scenario_definitions_include_baseline_and_adverse() -> None:
    output = scenario_definitions_to_frame((BASELINE_SCENARIO, ADVERSE_SCENARIO))

    assert set(output["scenario_id"]) == {"baseline", "adverse"}


def test_estimate_capital_impact_creates_breach_flags() -> None:
    dataframe = pd.DataFrame(
        {
            "projected_npl_proxy_ratio": [0.05],
            "baseline_npl_proxy_ratio": [0.01],
            "cet1_ratio_transitional": [0.09],
        }
    )

    output = estimate_capital_impact(
        dataframe,
        loss_given_npl_increase=0.50,
        cet1_threshold=0.08,
    )

    assert "capital_impact" in output.columns
    assert "post_stress_cet1_ratio" in output.columns
    assert "breaches_cet1_threshold" in output.columns
    assert output.loc[0, "capital_impact"] == pytest.approx(0.02)
    assert output.loc[0, "post_stress_cet1_ratio"] == pytest.approx(0.07)
    assert bool(output.loc[0, "breaches_cet1_threshold"]) is True
