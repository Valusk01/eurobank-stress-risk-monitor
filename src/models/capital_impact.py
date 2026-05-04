"""
Capital-impact calculations for scenario analysis.

This module converts model-implied credit-quality deterioration into a simple
capital-impact estimate.

The approach is intentionally transparent. It is not a supervisory capital
projection model. It provides a reproducible public-data approximation.
"""

from __future__ import annotations

import pandas as pd

DEFAULT_LOSS_GIVEN_NPL_INCREASE = 0.45
DEFAULT_CET1_THRESHOLD = 0.08
DEFAULT_MANAGEMENT_BUFFER_THRESHOLD = 0.105


def estimate_capital_impact(
    dataframe: pd.DataFrame,
    *,
    loss_given_npl_increase: float = DEFAULT_LOSS_GIVEN_NPL_INCREASE,
    cet1_threshold: float = DEFAULT_CET1_THRESHOLD,
    management_buffer_threshold: float = DEFAULT_MANAGEMENT_BUFFER_THRESHOLD,
) -> pd.DataFrame:
    """
    Estimate simplified capital impact from projected NPL proxy deterioration.

    Parameters
    ----------
    dataframe:
        Scenario result table containing projected and baseline NPL proxy ratios.
    loss_given_npl_increase:
        Assumed capital loss per unit increase in the NPL proxy ratio.
    cet1_threshold:
        Hard CET1 threshold used for breach flag.
    management_buffer_threshold:
        Softer management-buffer threshold.

    Returns
    -------
    pd.DataFrame
        Scenario results enriched with capital-impact metrics.
    """
    output = dataframe.copy()

    output["npl_proxy_increase"] = (
        output["projected_npl_proxy_ratio"] - output["baseline_npl_proxy_ratio"]
    ).clip(lower=0)

    output["capital_impact"] = output["npl_proxy_increase"] * loss_given_npl_increase

    output["post_stress_cet1_ratio"] = (
        output["cet1_ratio_transitional"] - output["capital_impact"]
    )

    output["cet1_threshold"] = cet1_threshold
    output["management_buffer_threshold"] = management_buffer_threshold

    output["breaches_cet1_threshold"] = (
        output["post_stress_cet1_ratio"] < cet1_threshold
    )

    output["breaches_management_buffer"] = (
        output["post_stress_cet1_ratio"] < management_buffer_threshold
    )

    output["loss_given_npl_increase"] = loss_given_npl_increase

    return output
