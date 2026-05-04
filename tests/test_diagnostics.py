import pandas as pd
from src.models.diagnostics import calculate_vif, residual_summary


def test_residual_summary_returns_expected_keys() -> None:
    residuals = pd.Series([1.0, -1.0, 0.0])

    output = residual_summary(residuals)

    assert "residual_mean" in output
    assert "residual_std" in output
    assert output["residual_min"] == -1.0
    assert output["residual_max"] == 1.0


def test_calculate_vif_returns_variables() -> None:
    dataframe = pd.DataFrame(
        {
            "x1": [1.0, 2.0, 3.0, 4.0],
            "x2": [2.0, 3.0, 4.0, 5.0],
        }
    )

    output = calculate_vif(dataframe, ["x1", "x2"])

    assert set(output["variable"]) == {"x1", "x2"}
