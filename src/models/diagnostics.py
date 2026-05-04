"""
Econometric diagnostics for stress-testing models.

The diagnostics here are intentionally lightweight and interpretable. They are
designed for a public-data macro-financial stress-testing project, not for a
full supervisory model validation framework.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.stats.outliers_influence import variance_inflation_factor


def calculate_vif(
    dataframe: pd.DataFrame,
    explanatory_columns: list[str],
) -> pd.DataFrame:
    """
    Calculate variance inflation factors for explanatory variables.

    Parameters
    ----------
    dataframe:
        Model dataset.
    explanatory_columns:
        Columns to include in the VIF calculation.

    Returns
    -------
    pd.DataFrame
        One row per explanatory variable.
    """
    usable = dataframe[explanatory_columns].replace([np.inf, -np.inf], np.nan)
    usable = usable.dropna()

    if usable.empty or len(explanatory_columns) <= 1:
        return pd.DataFrame(columns=["variable", "vif"])

    values = usable.astype(float).to_numpy()

    rows = []
    for index, column in enumerate(explanatory_columns):
        rows.append(
            {
                "variable": column,
                "vif": float(variance_inflation_factor(values, index)),
            }
        )

    return pd.DataFrame(rows)


def residual_summary(residuals: pd.Series) -> dict[str, float]:
    """
    Summarise residuals from an econometric model.
    """
    clean = pd.to_numeric(residuals, errors="coerce").dropna()

    if clean.empty:
        return {
            "residual_mean": float("nan"),
            "residual_std": float("nan"),
            "residual_min": float("nan"),
            "residual_max": float("nan"),
        }

    return {
        "residual_mean": float(clean.mean()),
        "residual_std": float(clean.std()),
        "residual_min": float(clean.min()),
        "residual_max": float(clean.max()),
    }


def coefficient_frame(
    *,
    variables: list[str],
    coefficients: pd.Series,
    standard_errors: pd.Series,
    p_values: pd.Series,
    model_name: str,
) -> pd.DataFrame:
    """
    Convert model coefficient outputs into a tidy DataFrame.
    """
    rows = []

    for variable in variables:
        rows.append(
            {
                "model_name": model_name,
                "variable": variable,
                "coefficient": float(coefficients.get(variable, float("nan"))),
                "standard_error": float(standard_errors.get(variable, float("nan"))),
                "p_value": float(p_values.get(variable, float("nan"))),
            }
        )

    return pd.DataFrame(rows)
