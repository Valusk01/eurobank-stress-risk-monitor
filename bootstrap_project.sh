#!/bin/bash

set -e

echo "Creating EuroBank Stress & Systemic Risk Monitor foundation..."

mkdir -p data/raw data/interim data/processed
mkdir -p notebooks
mkdir -p src/data src/database src/features src/models src/network src/reporting src/visualization src/utils
mkdir -p app/pages
mkdir -p tests
mkdir -p outputs/figures outputs/tables outputs/reports
mkdir -p docs

touch data/raw/.gitkeep data/interim/.gitkeep data/processed/.gitkeep
touch outputs/figures/.gitkeep outputs/tables/.gitkeep outputs/reports/.gitkeep

touch src/__init__.py
touch src/data/__init__.py
touch src/database/__init__.py
touch src/features/__init__.py
touch src/models/__init__.py
touch src/network/__init__.py
touch src/reporting/__init__.py
touch src/visualization/__init__.py
touch src/utils/__init__.py
touch tests/__init__.py

cat > requirements.txt <<'EOF'
pandas
numpy
polars
pyarrow
duckdb
requests
pydantic
pydantic-settings
python-dotenv
statsmodels
linearmodels
scikit-learn
scipy
networkx
plotly
streamlit
altair
matplotlib
openpyxl
xlsxwriter
pytest
pytest-cov
ruff
black
mypy
pre-commit
jupyter
ipykernel
nbformat
EOF

cat > pyproject.toml <<'EOF'
[project]
name = "eurobank-stress-risk-monitor"
version = "0.1.0"
description = "A public-data macroprudential stress-testing and systemic-risk monitoring platform for European banks."
readme = "README.md"
requires-python = ">=3.11"
authors = [
    { name = "Project Author" }
]
license = { text = "MIT" }

[tool.black]
line-length = 88
target-version = ["py311"]

[tool.ruff]
line-length = 88
target-version = "py311"
src = ["src", "tests", "app"]

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
ignore = []

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
addopts = "-ra --strict-markers"

[tool.mypy]
python_version = "3.11"
files = ["src"]
warn_unused_configs = true
warn_return_any = true
warn_unused_ignores = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
no_implicit_optional = true
check_untyped_defs = true
ignore_missing_imports = true
EOF

cat > .gitignore <<'EOF'
# Python environments
.venv/
venv/
env/
ENV/

# Python cache
__pycache__/
*.py[cod]
*.pyo
*.pyd
.pytest_cache/
.mypy_cache/
.ruff_cache/
.coverage
htmlcov/

# Environment variables
.env

# Data files: keep folders with .gitkeep, ignore actual data
data/raw/*
!data/raw/.gitkeep
data/interim/*
!data/interim/.gitkeep
data/processed/*
!data/processed/.gitkeep

# Outputs: keep folders with .gitkeep, ignore generated outputs
outputs/figures/*
!outputs/figures/.gitkeep
outputs/tables/*
!outputs/tables/.gitkeep
outputs/reports/*
!outputs/reports/.gitkeep

# Notebooks
.ipynb_checkpoints/

# OS files
.DS_Store
Thumbs.db

# IDE files
.vscode/
.idea/

# Logs
*.log
logs/

# Build artifacts
dist/
build/
*.egg-info/
EOF

cat > .env.example <<'EOF'
APP_TITLE="EuroBank Stress & Systemic Risk Monitor"
LOG_LEVEL="INFO"
EOF

cat > Makefile <<'EOF'
.PHONY: install test lint format typecheck check clean

install:
	pip install -r requirements.txt

test:
	python -m pytest

lint:
	ruff check .

format:
	black .

typecheck:
	mypy src

check:
	ruff check .
	black --check .
	mypy src
	python -m pytest

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	rm -f .coverage
EOF

cat > .pre-commit-config.yaml <<'EOF'
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.6.9
    hooks:
      - id: ruff
        args: [--fix]

  - repo: https://github.com/psf/black
    rev: 24.8.0
    hooks:
      - id: black
EOF

cat > src/config.py <<'EOF'
"""Project configuration for the EuroBank Stress & Systemic Risk Monitor."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    """Application settings loaded from defaults and environment variables."""

    app_title: str = "EuroBank Stress & Systemic Risk Monitor"
    log_level: str = "INFO"

    project_root: Path = Field(default=PROJECT_ROOT)

    data_dir: Path = Field(default=PROJECT_ROOT / "data")
    raw_data_dir: Path = Field(default=PROJECT_ROOT / "data" / "raw")
    interim_data_dir: Path = Field(default=PROJECT_ROOT / "data" / "interim")
    processed_data_dir: Path = Field(default=PROJECT_ROOT / "data" / "processed")

    output_dir: Path = Field(default=PROJECT_ROOT / "outputs")
    figures_dir: Path = Field(default=PROJECT_ROOT / "outputs" / "figures")
    tables_dir: Path = Field(default=PROJECT_ROOT / "outputs" / "tables")
    reports_dir: Path = Field(default=PROJECT_ROOT / "outputs" / "reports")

    database_path: Path = Field(
        default=PROJECT_ROOT / "data" / "processed" / "eurobank_monitor.duckdb"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached project settings."""
    return Settings()
EOF

cat > src/utils/paths.py <<'EOF'
"""Path utilities for reproducible project directory handling."""

from pathlib import Path


def get_project_root() -> Path:
    """Return the repository root path."""
    return Path(__file__).resolve().parents[2]


def ensure_directory(path: Path) -> Path:
    """Create a directory if it does not already exist and return the path."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def ensure_project_directories() -> list[Path]:
    """Ensure required data and output directories exist."""
    root = get_project_root()
    directories = [
        root / "data" / "raw",
        root / "data" / "interim",
        root / "data" / "processed",
        root / "outputs" / "figures",
        root / "outputs" / "tables",
        root / "outputs" / "reports",
    ]

    for directory in directories:
        ensure_directory(directory)

    return directories
EOF

cat > src/utils/logging.py <<'EOF'
"""Logging utilities for production modules."""

import logging
from logging import Logger


LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def configure_logging(level: str = "INFO") -> None:
    """Configure project-wide logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format=LOG_FORMAT,
        force=True,
    )


def get_logger(name: str) -> Logger:
    """Return a named logger."""
    return logging.getLogger(name)
EOF

cat > src/utils/constants.py <<'EOF'
"""Shared constants for the EuroBank Stress & Systemic Risk Monitor."""

EURO_AREA_COUNTRY_CODES: tuple[str, ...] = (
    "AT",
    "BE",
    "HR",
    "CY",
    "EE",
    "FI",
    "FR",
    "DE",
    "GR",
    "IE",
    "IT",
    "LV",
    "LT",
    "LU",
    "MT",
    "NL",
    "PT",
    "SK",
    "SI",
    "ES",
)
EOF

cat > src/utils/helpers.py <<'EOF'
"""General helper functions.

This module will contain reusable utility functions that do not belong to a more
specific project module.
"""

from pathlib import Path


def path_exists(path: Path) -> bool:
    """Return True if a path exists."""
    return path.exists()
EOF

cat > src/data/download_eba.py <<'EOF'
"""Download and stage public EBA datasets.

This module will be implemented by a later agent. It will only use free and
publicly available European Banking Authority data sources.
"""
EOF

cat > src/data/download_ecb.py <<'EOF'
"""Download and stage public ECB Data Portal datasets.

This module will be implemented by a later agent using only free ECB data.
"""
EOF

cat > src/data/download_eurostat.py <<'EOF'
"""Download and stage public Eurostat datasets.

This module will be implemented by a later agent using only free Eurostat data.
"""
EOF

cat > src/data/download_climate.py <<'EOF'
"""Download and stage public climate-related datasets.

This module will be implemented later if suitable free climate data are selected.
"""
EOF

cat > src/data/build_bank_panel.py <<'EOF'
"""Build the bank-level analytical panel.

This module will later combine cleaned public banking data into reproducible
bank-level analytical tables.
"""
EOF

cat > src/data/build_macro_panel.py <<'EOF'
"""Build the country-level macroeconomic panel.

This module will later harmonise public macroeconomic indicators by country and
time period.
"""
EOF

cat > src/data/build_exposure_panel.py <<'EOF'
"""Build bank exposure panels.

This module will later process public exposure data such as sovereign exposures
where available.
"""
EOF

cat > src/data/validation.py <<'EOF'
"""Data validation utilities.

This module will later contain schema checks, missing-value checks, and data
quality diagnostics for public datasets.
"""
EOF

cat > src/database/schema.py <<'EOF'
"""Database schema definitions.

This module will later define DuckDB table schemas for the analytical database.
"""
EOF

cat > src/database/load_duckdb.py <<'EOF'
"""DuckDB loading utilities.

This module will later load processed public-data tables into a local DuckDB
database.
"""
EOF

cat > src/database/queries.py <<'EOF'
"""Reusable database queries.

This module will later expose query functions for dashboard and reporting layers.
"""
EOF

cat > src/features/bank_indicators.py <<'EOF'
"""Bank-level financial and risk indicators.

This module will later calculate capital, asset-quality, profitability, and
balance-sheet indicators.
"""
EOF

cat > src/features/macro_indicators.py <<'EOF'
"""Macroeconomic indicator construction.

This module will later transform public country-level macro data into modelling
features.
"""
EOF

cat > src/features/financial_conditions.py <<'EOF'
"""Financial conditions indicators.

This module will later create interest-rate, credit, and market-stress indicators
from free public sources.
"""
EOF

cat > src/features/sovereign_exposure.py <<'EOF'
"""Sovereign exposure indicators.

This module will later calculate concentration and vulnerability metrics from
public sovereign exposure data.
"""
EOF

cat > src/features/vulnerability_score.py <<'EOF'
"""Bank vulnerability scoring framework.

This module will later implement a transparent and decomposable vulnerability
score.
"""
EOF

cat > src/models/panel_stress_model.py <<'EOF'
"""Panel stress-testing models.

This module will later estimate interpretable macro-financial panel models.
"""
EOF

cat > src/models/scenario_engine.py <<'EOF'
"""Scenario simulation engine.

This module will later apply adverse macro-financial shocks to bank-level risk
indicators.
"""
EOF

cat > src/models/capital_impact.py <<'EOF'
"""Capital impact calculations.

This module will later estimate post-stress capital effects under scenario
assumptions.
"""
EOF

cat > src/models/sensitivity_analysis.py <<'EOF'
"""Sensitivity analysis tools.

This module will later test how results change under alternative assumptions.
"""
EOF

cat > src/models/diagnostics.py <<'EOF'
"""Model diagnostics.

This module will later contain econometric diagnostics and validation checks.
"""
EOF

cat > src/network/build_network.py <<'EOF'
"""Network construction utilities.

This module will later build common-exposure or bank-sovereign networks from
public exposure data.
"""
EOF

cat > src/network/metrics.py <<'EOF'
"""Systemic-risk network metrics.

This module will later calculate centrality, concentration, and exposure-overlap
metrics.
"""
EOF

cat > src/network/visualization.py <<'EOF'
"""Network visualization utilities.

This module will later prepare network plots for dashboard and reporting use.
"""
EOF

cat > src/reporting/financial_stability_brief.py <<'EOF'
"""Financial Stability Brief generator.

This module will later generate concise analytical reports from selected stress
scenarios.
"""
EOF

cat > src/reporting/report_templates.py <<'EOF'
"""Report templates.

This module will later define reusable text and layout templates for analytical
outputs.
"""
EOF

cat > src/reporting/export.py <<'EOF'
"""Report export utilities.

This module will later export reports to Markdown, HTML, or PDF where feasible.
"""
EOF

cat > src/visualization/charts.py <<'EOF'
"""Charting utilities.

This module will later provide reusable plotting functions for risk indicators
and stress-test results.
"""
EOF

cat > src/visualization/maps.py <<'EOF'
"""Map visualization utilities.

This module will later prepare country-level geographic visualizations.
"""
EOF

cat > src/visualization/tables.py <<'EOF'
"""Table formatting utilities.

This module will later format analytical tables for dashboard and report outputs.
"""
EOF

cat > app/streamlit_app.py <<'EOF'
"""Streamlit dashboard placeholder for the EuroBank Stress & Systemic Risk Monitor."""

import streamlit as st

from src.config import get_settings

settings = get_settings()

st.set_page_config(
    page_title=settings.app_title,
    layout="wide",
)

st.title(settings.app_title)

st.sidebar.title("Navigation")
st.sidebar.info("Dashboard modules will be implemented in later development stages.")

st.markdown(
    """
    This dashboard is a placeholder for the EuroBank Stress & Systemic Risk Monitor.

    The final application will use only free and publicly available data to support
    macroprudential stress-testing, systemic-risk monitoring, and financial-stability
    analysis for European banks.
    """
)

st.header("Planned Modules")
st.write(
    """
    - Executive Overview
    - Bank Screener
    - Stress Scenario Simulator
    - Systemic-Risk Network
    - Country Macro Dashboard
    - Methodology
    - Financial Stability Brief Generator
    """
)

st.warning("No data pipeline or analytical model has been implemented yet.")
EOF

cat > app/pages/1_Executive_Overview.py <<'EOF'
"""Executive Overview dashboard page placeholder."""

import streamlit as st

st.title("Executive Overview")
st.info("This page will summarize key financial-stability indicators.")
EOF

cat > app/pages/2_Bank_Screener.py <<'EOF'
"""Bank Screener dashboard page placeholder."""

import streamlit as st

st.title("Bank Screener")
st.info("This page will allow users to filter and compare banks.")
EOF

cat > app/pages/3_Stress_Scenarios.py <<'EOF'
"""Stress Scenarios dashboard page placeholder."""

import streamlit as st

st.title("Stress Scenarios")
st.info("This page will host the scenario simulation interface.")
EOF

cat > app/pages/4_Systemic_Risk_Network.py <<'EOF'
"""Systemic-Risk Network dashboard page placeholder."""

import streamlit as st

st.title("Systemic-Risk Network")
st.info("This page will visualize common-exposure and systemic-risk networks.")
EOF

cat > app/pages/5_Country_Macro.py <<'EOF'
"""Country Macro dashboard page placeholder."""

import streamlit as st

st.title("Country Macro")
st.info("This page will show country-level macro-financial indicators.")
EOF

cat > app/pages/6_Methodology.py <<'EOF'
"""Methodology dashboard page placeholder."""

import streamlit as st

st.title("Methodology")
st.info("This page will document data sources, assumptions, models, and limitations.")
EOF

cat > tests/test_config.py <<'EOF'
"""Tests for project configuration."""

from pathlib import Path

from src.config import Settings, get_settings


def test_get_settings_returns_settings() -> None:
    """Settings loader should return a Settings instance."""
    settings = get_settings()
    assert isinstance(settings, Settings)


def test_settings_paths_are_paths() -> None:
    """Configured project paths should be pathlib Path objects."""
    settings = get_settings()
    assert isinstance(settings.project_root, Path)
    assert isinstance(settings.raw_data_dir, Path)
    assert isinstance(settings.database_path, Path)


def test_app_title_is_non_empty() -> None:
    """Application title should be configured."""
    settings = get_settings()
    assert settings.app_title
EOF

cat > tests/test_paths.py <<'EOF'
"""Tests for path utilities."""

from pathlib import Path

from src.utils.paths import (
    ensure_directory,
    ensure_project_directories,
    get_project_root,
)


def test_get_project_root_contains_pyproject() -> None:
    """Project root detection should identify the repository root."""
    root = get_project_root()
    assert (root / "pyproject.toml").exists()


def test_ensure_directory_creates_directory(tmp_path: Path) -> None:
    """ensure_directory should create a missing directory."""
    target = tmp_path / "new_directory"
    result = ensure_directory(target)

    assert result.exists()
    assert result.is_dir()


def test_ensure_project_directories() -> None:
    """Project directory creation should return existing directories."""
    directories = ensure_project_directories()

    assert directories
    assert all(directory.exists() for directory in directories)
EOF

cat > tests/test_logging.py <<'EOF'
"""Tests for logging utilities."""

import logging

from src.utils.logging import configure_logging, get_logger


def test_get_logger_returns_logger() -> None:
    """get_logger should return a standard Logger instance."""
    logger = get_logger("tests.example")
    assert isinstance(logger, logging.Logger)


def test_configure_logging_sets_level() -> None:
    """configure_logging should configure the root logger level."""
    configure_logging("DEBUG")
    root_logger = logging.getLogger()
    assert root_logger.level == logging.DEBUG
EOF

cat > tests/test_data_download.py <<'EOF'
"""Placeholder tests for future data-download modules."""


def test_data_download_placeholder() -> None:
    """Placeholder test until public data downloaders are implemented."""
    assert True
EOF

cat > tests/test_data_validation.py <<'EOF'
"""Placeholder tests for future data-validation logic."""


def test_data_validation_placeholder() -> None:
    """Placeholder test until data validation is implemented."""
    assert True
EOF

cat > tests/test_bank_indicators.py <<'EOF'
"""Placeholder tests for future bank-indicator calculations."""


def test_bank_indicators_placeholder() -> None:
    """Placeholder test until bank indicators are implemented."""
    assert True
EOF

cat > tests/test_vulnerability_score.py <<'EOF'
"""Placeholder tests for future vulnerability-score logic."""


def test_vulnerability_score_placeholder() -> None:
    """Placeholder test until vulnerability scoring is implemented."""
    assert True
EOF

cat > tests/test_scenario_engine.py <<'EOF'
"""Placeholder tests for future scenario-engine logic."""


def test_scenario_engine_placeholder() -> None:
    """Placeholder test until scenario simulation is implemented."""
    assert True
EOF

cat > tests/test_network_metrics.py <<'EOF'
"""Placeholder tests for future network metrics."""


def test_network_metrics_placeholder() -> None:
    """Placeholder test until network metrics are implemented."""
    assert True
EOF

cat > tests/test_reporting.py <<'EOF'
"""Placeholder tests for future reporting logic."""


def test_reporting_placeholder() -> None:
    """Placeholder test until report generation is implemented."""
    assert True
EOF

cat > README.md <<'EOF'
# EuroBank Stress & Systemic Risk Monitor

## Overview

The EuroBank Stress & Systemic Risk Monitor is a Python-based platform for macroprudential stress testing and systemic-risk monitoring of European banks using only free and publicly available data.

The project is designed as a professional analytical tool, not as a notebook-only portfolio exercise. Production code lives inside `src/`, data are separated by processing stage, and outputs are generated reproducibly.

## Motivation

The project is intended to demonstrate skills relevant to financial-stability, banking-risk, macroprudential-policy, and stress-testing work. It aims to combine public banking, macroeconomic, financial, sovereign, and climate-related data into a transparent analytical workflow.

## Project Scope

Planned components include:

- public data collection;
- data validation and transformation;
- analytical database construction;
- bank vulnerability indicators;
- macro-financial stress-testing models;
- scenario simulation;
- systemic-risk and common-exposure network analysis;
- dashboard visualisation;
- automated analytical reporting.

## Free Data Sources

The project will use only free and publicly available data sources, including potential sources such as:

- European Banking Authority;
- ECB Data Portal;
- Eurostat;
- OECD public data, where appropriate;
- World Bank Open Data, where appropriate;
- NGFS or European Environment Agency public data, where appropriate.

Paid, proprietary, paywalled, or institution-only datasets are excluded.

## Planned Architecture

The repository separates:

- production source code in `src/`;
- raw, interim, and processed data in `data/`;
- exploratory notebooks in `notebooks/`;
- dashboard code in `app/`;
- tests in `tests/`;
- generated charts, tables, and reports in `outputs/`;
- documentation in `docs/`.

## Repository Structure

```text
eurobank-stress-risk-monitor/
├── app/
├── data/
├── docs/
├── notebooks/
├── outputs/
├── src/
├── tests/
├── README.md
├── requirements.txt
├── pyproject.toml
├── Makefile
└── .env.example