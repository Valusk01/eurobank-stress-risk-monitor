from pathlib import Path

import pandas as pd
from src.reporting.export import (
    dataframe_to_markdown,
    export_table,
    write_markdown_report,
)


def test_dataframe_to_markdown_returns_table() -> None:
    dataframe = pd.DataFrame({"a": [1], "b": [2]})

    output = dataframe_to_markdown(dataframe)

    assert "| a" in output
    assert "| b" in output


def test_dataframe_to_markdown_handles_empty_dataframe() -> None:
    dataframe = pd.DataFrame()

    output = dataframe_to_markdown(dataframe)

    assert "No data available" in output


def test_write_markdown_report(tmp_path: Path) -> None:
    output_path = tmp_path / "report.md"

    result = write_markdown_report("# Test", output_path)

    assert result.exists()
    assert result.read_text(encoding="utf-8") == "# Test"


def test_export_table(tmp_path: Path) -> None:
    output_path = tmp_path / "table.csv"
    dataframe = pd.DataFrame({"a": [1]})

    result = export_table(dataframe, output_path)

    assert result.exists()
