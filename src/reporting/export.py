"""
Export helpers for automated reports and tables.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def _escape_markdown_cell(value: object) -> str:
    """
    Convert a value to a Markdown-safe table cell.
    """
    if pd.isna(value):
        return ""

    text = str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def dataframe_to_markdown(dataframe: pd.DataFrame, *, max_rows: int = 20) -> str:
    """
    Convert a DataFrame to a Markdown table without optional dependencies.

    Parameters
    ----------
    dataframe:
        DataFrame to convert.
    max_rows:
        Maximum number of rows to include.

    Returns
    -------
    str
        Markdown table.
    """
    if dataframe.empty:
        return "_No data available._"

    limited = dataframe.head(max_rows).copy()
    columns = [str(column) for column in limited.columns]

    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join(["---"] * len(columns)) + " |"

    rows = []
    for row in limited.itertuples(index=False, name=None):
        cells = [_escape_markdown_cell(value) for value in row]
        rows.append("| " + " | ".join(cells) + " |")

    return "\n".join([header, separator, *rows])


def write_markdown_report(content: str, output_path: Path) -> Path:
    """
    Write a Markdown report to disk.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return output_path


def write_html_report(markdown_content: str, output_path: Path) -> Path:
    """
    Write a simple standalone HTML report.

    This avoids adding new dependencies. The Markdown content is embedded inside
    a preformatted reporting layout.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    escaped = (
        markdown_content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>EuroBank Financial Stability Brief</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      line-height: 1.55;
      max-width: 1100px;
      margin: 40px auto;
      padding: 0 24px;
      color: #1f2937;
    }}
    pre {{
      white-space: pre-wrap;
      background: #f9fafb;
      border: 1px solid #e5e7eb;
      border-radius: 8px;
      padding: 24px;
    }}
  </style>
</head>
<body>
<pre>{escaped}</pre>
</body>
</html>
"""

    output_path.write_text(html, encoding="utf-8")
    return output_path


def export_table(dataframe: pd.DataFrame, output_path: Path) -> Path:
    """
    Export a DataFrame as CSV.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_csv(output_path, index=False)
    return output_path
