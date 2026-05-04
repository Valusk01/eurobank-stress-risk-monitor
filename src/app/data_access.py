"""
Data-access helpers for the Streamlit dashboard.

The dashboard reads from the DuckDB analytical database, not directly from raw
or processed files. This keeps the app aligned with the reproducible analytical
pipeline.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st
from src.config import get_settings


@st.cache_data(show_spinner=False)
def run_query(sql: str) -> pd.DataFrame:
    """
    Run a SQL query against the analytical DuckDB database.
    """
    settings = get_settings()
    database_path = settings.database_path

    if not Path(database_path).exists():
        st.error(
            "Analytical database not found. Run "
            "`python -m src.data.build_all_processed` before launching "
            "the dashboard."
        )
        return pd.DataFrame()

    with duckdb.connect(str(database_path), read_only=True) as connection:
        return connection.execute(sql).fetchdf()


@st.cache_data(show_spinner=False)
def get_table(table_name: str) -> pd.DataFrame:
    """
    Load a full DuckDB table into a DataFrame.
    """
    safe_table_name = table_name.replace('"', "")
    return run_query(f'SELECT * FROM "{safe_table_name}"')


@st.cache_data(show_spinner=False)
def get_available_countries() -> list[str]:
    """
    Return available country codes from vulnerability scores.
    """
    data = run_query("""
        SELECT DISTINCT country_code
        FROM vulnerability_scores
        WHERE country_code IS NOT NULL
        ORDER BY country_code
        """)

    if data.empty:
        return []

    countries = data["country_code"].dropna().astype(str).tolist()
    return list(countries)


@st.cache_data(show_spinner=False)
def get_available_scenarios() -> list[str]:
    """
    Return available stress scenario IDs.
    """
    data = run_query("""
        SELECT DISTINCT scenario_id
        FROM capital_impact_results
        ORDER BY scenario_id
        """)

    if data.empty:
        return []

    scenarios = data["scenario_id"].dropna().astype(str).tolist()
    return list(scenarios)
