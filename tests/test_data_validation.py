from pathlib import Path

import pandas as pd
import pytest
from src.data.validation import (
    check_missing_share,
    check_not_empty,
    check_unique_key,
    raise_if_failed,
    require_columns,
    require_file,
    validation_results_to_frame,
)


def test_require_file_raises_for_missing_file(tmp_path: Path) -> None:
    missing_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        require_file(missing_path)


def test_require_columns_detects_missing_columns() -> None:
    dataframe = pd.DataFrame({"a": [1], "b": [2]})

    result = require_columns(dataframe, ["a", "c"], table_name="test_table")

    assert result.passed is False
    assert "c" in result.message


def test_check_not_empty_passes_for_non_empty_dataframe() -> None:
    dataframe = pd.DataFrame({"a": [1]})

    result = check_not_empty(dataframe, table_name="test_table")

    assert result.passed is True


def test_check_unique_key_detects_duplicates() -> None:
    dataframe = pd.DataFrame({"id": [1, 1], "value": [10, 20]})

    result = check_unique_key(dataframe, ["id"], table_name="test_table")

    assert result.passed is False
    assert result.row_count == 1


def test_check_missing_share() -> None:
    dataframe = pd.DataFrame({"value": [1.0, None, 3.0]})

    result = check_missing_share(
        dataframe,
        "value",
        table_name="test_table",
        max_missing_share=0.50,
    )

    assert result.passed is True


def test_validation_results_to_frame() -> None:
    dataframe = pd.DataFrame({"a": [1]})
    result = check_not_empty(dataframe, table_name="test_table")

    output = validation_results_to_frame([result])

    assert list(output.columns) == ["check_name", "passed", "message", "row_count"]


def test_raise_if_failed_raises() -> None:
    dataframe = pd.DataFrame()

    result = check_not_empty(dataframe, table_name="test_table")

    with pytest.raises(ValueError):
        raise_if_failed([result])
