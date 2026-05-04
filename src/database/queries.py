"""
Reusable DuckDB queries for the analytical database.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from src.config import get_settings


def query_database(
    sql: str,
    *,
    database_path: Path | None = None,
) -> pd.DataFrame:
    """
    Execute a SQL query against the analytical DuckDB database.
    """
    settings = get_settings()
    db_path = database_path or settings.database_path

    with duckdb.connect(str(db_path), read_only=True) as connection:
        return connection.execute(sql).fetchdf()


def list_tables(*, database_path: Path | None = None) -> pd.DataFrame:
    """
    List available tables in the analytical database.
    """
    return query_database(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'main'
        ORDER BY table_name
        """,
        database_path=database_path,
    )


def preview_table(
    table_name: str,
    *,
    limit: int = 10,
    database_path: Path | None = None,
) -> pd.DataFrame:
    """
    Return the first rows of a table.
    """
    safe_table_name = table_name.replace('"', "")

    return query_database(
        f'SELECT * FROM "{safe_table_name}" LIMIT {limit}',
        database_path=database_path,
    )
