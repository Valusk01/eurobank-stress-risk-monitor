import pandas as pd
from src.features.bank_indicators import KEY_METRIC_ITEM_MAP


def test_key_metric_item_map_contains_core_capital_indicators() -> None:
    assert KEY_METRIC_ITEM_MAP["2421107"] == "total_risk_exposure_amount"
    assert KEY_METRIC_ITEM_MAP["2421109"] == "cet1_ratio_transitional"
    assert KEY_METRIC_ITEM_MAP["2421116"] == "leverage_ratio_transitional"


def test_rwa_density_formula() -> None:
    dataframe = pd.DataFrame(
        {
            "total_risk_exposure_amount": [50.0],
            "leverage_exposure_measure": [100.0],
        }
    )

    dataframe["rwa_density"] = (
        dataframe["total_risk_exposure_amount"] / dataframe["leverage_exposure_measure"]
    )

    assert dataframe.loc[0, "rwa_density"] == 0.5
