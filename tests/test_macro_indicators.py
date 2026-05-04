import pandas as pd
from src.features.macro_indicators import _risk_percentile


def test_macro_risk_percentile_higher_is_riskier() -> None:
    series = pd.Series([1.0, 2.0, 3.0])

    result = _risk_percentile(series, higher_is_riskier=True)

    assert result.iloc[2] > result.iloc[0]


def test_macro_risk_percentile_lower_is_riskier() -> None:
    series = pd.Series([1.0, 2.0, 3.0])

    result = _risk_percentile(series, higher_is_riskier=False)

    assert result.iloc[0] > result.iloc[2]
