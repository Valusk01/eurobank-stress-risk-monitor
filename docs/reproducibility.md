# Reproducibility

## Purpose

This document explains how to reproduce the project outputs from the repository.

The project is designed to be reproducible using Python, public data, and a deterministic pipeline.

---

## Environment

Recommended Python version:

```text
Python 3.11 or newer
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Configuration

The project uses central configuration in:

```text
src/config.py
```

Optional environment variables can be defined in:

```text
.env
```

An example file is provided:

```text
.env.example
```

---

## Full Rebuild

From the project root, run:

```bash
python -m src.data.build_all_processed
```

This rebuilds:

- processed tables;
- feature tables;
- model outputs;
- scenario outputs;
- network outputs;
- DuckDB database;
- automated reports.

---

## Individual Pipeline Steps

### Download / ingest public data

```bash
python -m src.data.download_eba
python -m src.data.download_ecb
python -m src.data.download_eurostat
python -m src.data.download_gleif
```

### Build processed panels

```bash
python -m src.data.build_all_processed
```

### Build model outputs only

```bash
python -m src.models.panel_stress_model
```

### Build scenario outputs only

```bash
python -m src.models.scenario_engine
python -m src.models.sensitivity_analysis
```

### Build network outputs only

```bash
python -m src.network.build_all_networks
```

### Build reports only

```bash
python -m src.reporting.financial_stability_brief
```

---

## Dashboard

Run:

```bash
streamlit run app/streamlit_app.py
```

The dashboard reads from:

```text
data/processed/eurobank_monitor.duckdb
```

If the database does not exist, run:

```bash
python -m src.data.build_all_processed
```

---

## Tests

Run:

```bash
python -m pytest
```

Run code quality checks:

```bash
ruff check .
black --check .
mypy src
```

Run all checks:

```bash
make check
```

---

## Expected Outputs

After a successful full rebuild, expected outputs include:

```text
data/processed/eurobank_monitor.duckdb
data/processed/vulnerability_scores.parquet
data/processed/capital_impact_results.parquet
data/processed/network_metrics.parquet
outputs/reports/financial_stability_brief.md
outputs/reports/financial_stability_brief.html
outputs/tables/top_vulnerable_banks.csv
outputs/tables/scenario_summary.csv
outputs/tables/network_summary.csv
outputs/tables/top_network_nodes.csv
outputs/figures/bank_sovereign_network.html
outputs/figures/common_exposure_network.html
```

---

## GitHub Reproducibility Strategy

Raw data should generally not be committed.

Recommended GitHub strategy:

- keep `data/raw/` ignored;
- keep large generated files out of version control where possible;
- include a prepared demo DuckDB database if deploying Streamlit;
- document how to rebuild all outputs from public sources.

---

## Streamlit Deployment Strategy

For public deployment, the best approach is:

```text
commit a prepared analytical DuckDB database
deploy dashboard from GitHub
avoid rebuilding all raw data during app startup
```

The dashboard should load quickly and should not depend on repeated public API calls at runtime.

---

## Known External Dependencies

The project depends on public endpoints from:

- EBA;
- ECB Data Portal;
- Eurostat;
- GLEIF.

These endpoints may change over time.

If a download fails, check:

- source URL;
- API documentation;
- internet connection;
- provider availability.

---

## Determinism

Most outputs are deterministic given the same input data.

Network visualisation layouts use fixed seeds where applicable.

External public data may change if providers update files or metadata.