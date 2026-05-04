"""
Data validation utilities for raw and processed analytical datasets.

This module contains lightweight validation functions used by the data
cleaning pipeline. The goal is not to enforce a rigid supervisory schema
before inspecting the public files, but to provide robust checks for paths,
required columns, duplicate keys, missing values, and table quality.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class ValidationResult:
    """
    Result of a validation check.

    Attributes
    ----------
    check_name:
        Name of the validation check.
    passed:
        Whether the check passed.
    message:
        Human-readable validation message.
    row_count:
        Optional number of rows affected by the check.
    """

    check_name: str
    passed: bool
    message: str
    row_count: int | None = None


def require_file(path: Path) -> None:
    """
    Raise FileNotFoundError if a required file does not exist.
    """
    if not path.exists():
        msg = f"Required file does not exist: {path}"
        raise FileNotFoundError(msg)


def require_columns(
    dataframe: pd.DataFrame,
    required_columns: list[str],
    *,
    table_name: str,
) -> ValidationResult:
    """
    Validate that a DataFrame contains required columns.
    """
    missing_columns = [
        column for column in required_columns if column not in dataframe.columns
    ]

    if missing_columns:
        return ValidationResult(
            check_name=f"{table_name}_required_columns",
            passed=False,
            message=f"Missing required columns: {missing_columns}",
            row_count=len(dataframe),
        )

    return ValidationResult(
        check_name=f"{table_name}_required_columns",
        passed=True,
        message="All required columns are present.",
        row_count=len(dataframe),
    )


def check_not_empty(dataframe: pd.DataFrame, *, table_name: str) -> ValidationResult:
    """
    Validate that a DataFrame is not empty.
    """
    return ValidationResult(
        check_name=f"{table_name}_not_empty",
        passed=not dataframe.empty,
        message=(
            f"{table_name} contains {len(dataframe):,} rows."
            if not dataframe.empty
            else f"{table_name} is empty."
        ),
        row_count=len(dataframe),
    )


def check_unique_key(
    dataframe: pd.DataFrame,
    key_columns: list[str],
    *,
    table_name: str,
) -> ValidationResult:
    """
    Validate that a combination of columns uniquely identifies rows.
    """
    missing_columns = [
        column for column in key_columns if column not in dataframe.columns
    ]

    if missing_columns:
        return ValidationResult(
            check_name=f"{table_name}_unique_key",
            passed=False,
            message=f"Cannot check key. Missing columns: {missing_columns}",
            row_count=len(dataframe),
        )

    duplicate_count = int(dataframe.duplicated(subset=key_columns).sum())

    return ValidationResult(
        check_name=f"{table_name}_unique_key",
        passed=duplicate_count == 0,
        message=(
            f"Key {key_columns} is unique."
            if duplicate_count == 0
            else f"Found {duplicate_count:,} duplicate rows for key {key_columns}."
        ),
        row_count=duplicate_count,
    )


def check_missing_share(
    dataframe: pd.DataFrame,
    column: str,
    *,
    table_name: str,
    max_missing_share: float,
) -> ValidationResult:
    """
    Validate that a column has an acceptable missing-value share.
    """
    if column not in dataframe.columns:
        return ValidationResult(
            check_name=f"{table_name}_{column}_missing_share",
            passed=False,
            message=f"Column does not exist: {column}",
            row_count=len(dataframe),
        )

    missing_share = float(dataframe[column].isna().mean())
    passed = missing_share <= max_missing_share

    return ValidationResult(
        check_name=f"{table_name}_{column}_missing_share",
        passed=passed,
        message=(
            f"Missing share for {column}: {missing_share:.2%}; "
            f"maximum allowed: {max_missing_share:.2%}."
        ),
        row_count=int(dataframe[column].isna().sum()),
    )


def validation_results_to_frame(results: list[ValidationResult]) -> pd.DataFrame:
    """
    Convert validation results to a DataFrame for storage.
    """
    return pd.DataFrame(
        [
            {
                "check_name": result.check_name,
                "passed": result.passed,
                "message": result.message,
                "row_count": result.row_count,
            }
            for result in results
        ]
    )


def raise_if_failed(results: list[ValidationResult]) -> None:
    """
    Raise ValueError if any validation result failed.
    """
    failed = [result for result in results if not result.passed]

    if failed:
        messages = "\n".join(
            f"- {result.check_name}: {result.message}" for result in failed
        )
        msg = f"Validation failed:\n{messages}"
        raise ValueError(msg)
