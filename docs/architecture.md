# Architecture

## Overview

The project architecture follows a layered analytical design.

```text
public data sources
        ↓
raw data storage
        ↓
clean processing layer
        ↓
feature engineering layer
        ↓
model and scenario layer
        ↓
network analysis layer
        ↓
DuckDB analytical database
        ↓
dashboard and reports
```

---

## Main Design Principles

The project follows these principles:

1. Use only free public data.
2. Keep raw data separate from processed data.
3. Keep production code in `src/`.
4. Use notebooks only for exploration.
5. Use DuckDB as the analytical database.
6. Use Streamlit only as the presentation layer.
7. Keep modelling outputs reproducible.
8. Document limitations clearly.
9. Avoid black-box scoring where possible.
10. Prefer transparent, decomposable indicators.

---

## Folder Architecture

```text
data/raw/
```

Stores downloaded public files and API responses.

```text
data/interim/
```

Reserved for intermediate transformations.

```text
data/processed/
```

Stores analytical Parquet tables and DuckDB database.

```text
src/data/
```

Data ingestion, cleaning, validation, and panel construction.

```text
src/database/
```

DuckDB schema loading and query helpers.

```text
src/features/
```

Bank, macro, credit-quality, sovereign, and vulnerability features.

```text
src/models/
```

Econometric model, scenario engine, capital-impact module, and sensitivity analysis.

```text
src/network/
```

Bank-sovereign and common-exposure network construction and metrics.

```text
src/app/
```

Dashboard data-access and chart helpers.

```text
src/reporting/
```

Automated reporting and export utilities.

```text
app/
```

Streamlit dashboard entry point and pages.

```text
outputs/
```

Generated reports, tables, and visualisations.

```text
tests/
```

Automated test suite.

---

## Data Flow

### Step 1: Ingestion

Downloaders ingest:

- EBA Transparency Exercise files;
- ECB Data Portal responses;
- Eurostat public datasets;
- GLEIF LEI records.

### Step 2: Processing

Raw inputs are converted into:

- `banks`
- `bank_panel`
- `exposure_panel`
- `macro_panel`
- `financial_conditions`

### Step 3: Feature Engineering

Processed panels are converted into:

- `bank_indicators`
- `credit_quality_indicators`
- `sovereign_indicators`
- `macro_indicators`
- `vulnerability_scores`

### Step 4: Modelling

The model layer creates:

- `stress_model_panel`
- `pooled_ols_coefficients`
- `pooled_ols_diagnostics`
- `fixed_effects_coefficients`
- `fixed_effects_diagnostics`
- `stress_model_predictions`

### Step 5: Scenario Analysis

The scenario layer creates:

- `stress_scenarios`
- `scenario_results`
- `capital_impact_results`
- `scenario_sensitivity_results`

### Step 6: Network Analysis

The network layer creates:

- `bank_sovereign_edges`
- `common_exposure_edges`
- `network_nodes`
- `network_metrics`

### Step 7: Database Loading

All analytical outputs are loaded into:

```text
data/processed/eurobank_monitor.duckdb
```

### Step 8: Presentation

The dashboard and reports query DuckDB.

---

## Dashboard Architecture

The dashboard is located in:

```text
app/
```

It uses helper modules from:

```text
src/app/
```

The dashboard reads from DuckDB using:

```text
src/app/data_access.py
```

Charts are created using:

```text
src/app/charts.py
```

The dashboard does not query raw data directly.

---

## Reporting Architecture

The reporting layer is located in:

```text
src/reporting/
```

It generates:

- Markdown report;
- HTML report;
- CSV tables.

The report is generated from DuckDB queries.

---

## Testing Architecture

The project uses:

- `pytest` for unit tests;
- `ruff` for linting;
- `black` for formatting;
- `mypy` for type checking.

Tests cover:

- configuration;
- paths;
- logging;
- download helpers;
- data validation;
- feature logic;
- model logic;
- scenario logic;
- network logic;
- reporting;
- dashboard chart helpers.

---

## Deployment Architecture

Recommended Streamlit deployment:

```text
GitHub repository
+ prepared DuckDB demo database
+ Streamlit Community Cloud
```

The deployed dashboard should not rebuild raw data at startup.

---

## Architecture Caveat

The architecture is designed for a portfolio-grade public-data project.

A production supervisory system would require:

- secure data access controls;
- confidential data handling;
- audit logging;
- production orchestration;
- robust API monitoring;
- model validation governance;
- supervisory review workflows.