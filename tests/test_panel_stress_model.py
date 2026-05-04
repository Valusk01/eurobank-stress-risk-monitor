import pandas as pd
from src.models.panel_stress_model import (
    DEPENDENT_VARIABLE,
    FIXED_EFFECTS_EXPLANATORY_COLUMNS,
    POOLED_EXPLANATORY_COLUMNS,
    _prepare_regression_data,
)


def test_dependent_variable_is_credit_quality_proxy() -> None:
    assert DEPENDENT_VARIABLE == "npl_proxy_ratio"


def test_pooled_model_contains_macro_risk() -> None:
    assert "macro_country_risk_score" in POOLED_EXPLANATORY_COLUMNS


def test_fixed_effects_model_excludes_macro_risk() -> None:
    assert "macro_country_risk_score" not in FIXED_EFFECTS_EXPLANATORY_COLUMNS


def test_prepare_regression_data_drops_missing_rows() -> None:
    dataframe = pd.DataFrame(
        {
            "bank_id": ["a", "b"],
            "country_code": ["IT", "DE"],
            "reference_date": pd.to_datetime(["2024-03-31", "2024-03-31"]),
            "npl_proxy_ratio": [0.01, None],
            "x1": [1.0, 2.0],
        }
    )

    output = _prepare_regression_data(dataframe, explanatory_columns=["x1"])

    assert len(output) == 1
    assert output.iloc[0]["bank_id"] == "a"
