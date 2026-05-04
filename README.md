# EuroBank Stress & Systemic Risk Monitor

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![DuckDB](https://img.shields.io/badge/DuckDB-Analytical%20Database-yellow)
![Tests](https://img.shields.io/badge/Tests-pytest-green)
![Code Style](https://img.shields.io/badge/Code%20Style-Black-black)
![Linting](https://img.shields.io/badge/Linting-Ruff-purple)
![Type Checking](https://img.shields.io/badge/Type%20Checking-mypy-blue)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

A public-data macroprudential stress-testing and systemic-risk monitoring platform for European banks.

The project combines data engineering, public supervisory data, econometric modelling, stress scenario simulation, systemic-risk network analysis, and an interactive Streamlit dashboard.

The project uses only free and publicly available data sources:

- European Banking Authority Transparency Exercise
- ECB Data Portal
- Eurostat
- GLEIF LEI reference data

No paid data sources such as Bloomberg, Refinitiv, Haver, Capital IQ, Orbis, or BankFocus are used.

---

## Project Motivation

This project was built as a portfolio-grade demonstration of skills relevant to macroprudential policy, financial stability analysis, stress testing, systemic-risk monitoring, and public-data analytics.

It is designed to show the ability to:

- collect and structure public financial data;
- build reproducible data pipelines;
- create bank-level analytical panels;
- estimate transparent macro-financial models;
- simulate adverse stress scenarios;
- calculate simplified capital impacts;
- build bank-sovereign and common-exposure networks;
- develop interactive dashboards and automated reporting outputs.

The project is not an official ECB, EBA, or supervisory stress-test model.

---

## Main Outputs

The project produces:

| Output | Description |
|---|---|
| Analytical DuckDB database | Central database used by the dashboard and reports |
| Processed Parquet tables | Clean bank, macro, exposure, feature, model, scenario, and network tables |
| Streamlit dashboard | Interactive visualisation and screening tool |
| Financial Stability Brief | Automated Markdown and HTML report |
| CSV supporting tables | Exportable tables for reporting |
| Network HTML files | Interactive Plotly network visualisations |

---

## Key Modules

### Data ingestion

Downloads or ingests public data from:

- EBA Transparency Exercise files;
- ECB Data Portal API;
- Eurostat public data API;
- GLEIF LEI API.

### Data processing

Builds:

- bank panel;
- macro panel;
- sovereign exposure panel;
- financial conditions panel;
- DuckDB analytical database.

### Feature engineering

Creates:

- capital indicators;
- leverage indicators;
- RWA density;
- credit-quality proxy;
- sovereign concentration indicators;
- macro-risk indicators;
- vulnerability scores.

### Econometric model

Estimates:

- pooled OLS baseline model with robust standard errors;
- bank fixed-effects specification where feasible;
- diagnostics and fitted values.

### Scenario engine

Simulates:

- baseline scenario;
- adverse scenario;
- severe adverse scenario;
- projected NPL proxy;
- simplified capital impact;
- post-stress CET1 ratio;
- breach flags;
- sensitivity analysis.

### Network module

Builds:

- bank-sovereign exposure network;
- bank-to-bank common-exposure network;
- centrality metrics;
- network visualisations.

### Dashboard

The Streamlit app includes:

- executive overview;
- bank screener;
- stress scenario page;
- systemic-risk network page;
- country macro-risk page;
- methodology page.

### Reporting

Generates:

- `outputs/reports/financial_stability_brief.md`
- `outputs/reports/financial_stability_brief.html`
- supporting CSV tables in `outputs/tables/`

---

## Repository Structure

```text
eurobank-stress-risk-monitor/
├── app/
│   ├── streamlit_app.py
│   └── pages/
├── data/
│   ├── raw/
│   ├── interim/
│   └── processed/
├── docs/
├── notebooks/
├── outputs/
│   ├── figures/
│   ├── reports/
│   └── tables/
├── src/
│   ├── app/
│   ├── data/
│   ├── database/
│   ├── features/
│   ├── models/
│   ├── network/
│   ├── reporting/
│   ├── utils/
│   └── visualization/
├── tests/
├── README.md
├── methodology.md
├── model_documentation.md
├── scenario_assumptions.md
├── data_dictionary.md
├── limitations.md
├── reproducibility.md
├── requirements.txt
├── pyproject.toml
└── Makefile
```

---

## Installation

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The project requires Python 3.11 or newer.

---

## Build the Full Pipeline

```bash
python -m src.data.build_all_processed
```

This command builds:

- processed analytical tables;
- feature outputs;
- econometric model outputs;
- scenario outputs;
- network outputs;
- DuckDB analytical database;
- automated reporting outputs.

---

## Run the Dashboard

```bash
streamlit run app/streamlit_app.py
```

Then open the local URL shown by Streamlit, usually:

```text
http://localhost:8501
```

---

## Run the Tests

```bash
python -m pytest
```

Run all quality checks:

```bash
ruff check .
black --check .
mypy src
python -m pytest
```

Or use:

```bash
make check
```

---

## Generated Outputs

Important generated outputs include:

```text
data/processed/eurobank_monitor.duckdb
data/processed/vulnerability_scores.parquet
data/processed/capital_impact_results.parquet
data/processed/network_metrics.parquet
outputs/reports/financial_stability_brief.md
outputs/reports/financial_stability_brief.html
outputs/figures/bank_sovereign_network.html
outputs/figures/common_exposure_network.html
```

Raw data and generated outputs may be excluded from version control depending on deployment strategy.

---

## Dashboard Deployment Note

For a public Streamlit deployment, the app should load from a prepared analytical DuckDB database or a lightweight demo dataset.

Rebuilding all raw public data automatically on deployment is not recommended because downloads may be slow, fragile, or dependent on external public endpoints.

---

## Main Limitations

This project is a public-data analytical tool. It does not use confidential supervisory microdata.

Important limitations:

- short public EBA panel;
- NPL variable is a proxy;
- scenario engine is simplified;
- no full multi-year balance-sheet projection;
- network analysis captures common exposures, not direct interbank contagion;
- results are not official ECB/EBA outputs.

---

## Portfolio Description

**EuroBank Stress & Systemic Risk Monitor** is a Python-based public-data platform for European bank stress testing and systemic-risk monitoring. It combines EBA Transparency Exercise data, ECB financial-condition indicators, Eurostat macroeconomic variables, and GLEIF LEI reference data to build bank vulnerability scores, econometric stress models, capital-impact simulations, bank-sovereign exposure networks, an interactive Streamlit dashboard, and automated financial stability reports.

---

## License and Data Use

The project code is intended for educational and portfolio purposes.

All data are obtained from public sources. Users should review the original data providers’ terms of use before redistributing data or deploying the application publicly.
