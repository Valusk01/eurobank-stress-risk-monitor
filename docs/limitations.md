# Limitations

## Purpose

This document records the main limitations of the EuroBank Stress & Systemic Risk Monitor.

The project is a public-data analytical prototype. It should not be interpreted as an official supervisory model.

---

## Data Limitations

### Public Data Only

The project uses only public data.

It does not use:

- confidential supervisory microdata;
- loan-level data;
- internal bank risk parameters;
- internal PD/LGD/EAD estimates;
- supervisory stress-test submissions;
- proprietary commercial databases.

### Short Panel

The EBA Transparency Exercise data used in the project cover a short reporting window.

This limits:

- dynamic modelling;
- lag structures;
- fixed-effects identification;
- time-series stress calibration;
- causal inference.

### LEI Mapping

Bank names are mapped using public GLEIF LEI data.

Some identifiers may not resolve because they may be:

- placeholders;
- legacy identifiers;
- non-current LEIs;
- malformed identifiers;
- internal reporting codes.

When GLEIF does not resolve a name, the dashboard falls back to the LEI code.

---

## Credit-Quality Proxy Limitations

The project does not observe an official bank-level NPL ratio directly.

Instead, it builds:

```text
npl_proxy_ratio
```

from EBA credit-risk rows associated with non-performing, defaulted, impaired, NPL, NPE, or Stage 3 labels/statuses.

This is a transparent public-data proxy.

It should not be interpreted as:

- an official NPL ratio;
- a supervisory asset-quality metric;
- an accounting impairment ratio;
- a direct measure of default probability.

---

## Macro Indicator Limitations

The macro indicators are simplified public-data measures.

They are useful for country-level screening, but they are not full macroeconomic scenario paths.

Limitations include:

- annual rather than fully quarterly dynamics in some datasets;
- possible missing country observations;
- imputation for incomplete country coverage;
- simplified aggregation of Eurostat dimensions;
- no full macroeconomic forecasting model.

---

## Econometric Model Limitations

The econometric model is a transparent baseline.

Limitations:

1. The panel is short.
2. The dependent variable is a proxy.
3. Some regressors are mechanically related.
4. Some variance inflation factors remain elevated.
5. Macro variables have limited time variation.
6. The fixed-effects model has limited within-bank variation.
7. Coefficients are not causal estimates.
8. The model does not include bank business-model categories.

The model should be interpreted as a public-data stress-testing baseline, not as a final risk model.

---

## Scenario Engine Limitations

The scenario engine is simplified.

It does not include:

- multi-year macro paths;
- net interest income;
- fee income;
- operating expenses;
- provision stock and flows;
- tax effects;
- management actions;
- balance-sheet growth;
- risk-weight migration;
- IFRS 9 staging dynamics;
- bank-specific capital requirements.

The capital impact formula is transparent but stylised.

---

## Threshold Limitations

The CET1 threshold and management buffer thresholds are illustrative.

They are not:

- Pillar 1 requirements plus buffers;
- P2R or P2G;
- MDA thresholds;
- bank-specific supervisory capital requirements.

The breach flags should be read as screening indicators only.

---

## Network Analysis Limitations

The network analysis is based on public EBA sovereign exposure data.

It does not represent:

- direct interbank lending;
- direct counterparty exposures;
- derivatives counterparty networks;
- liquidity contagion;
- funding contagion;
- payment-system exposures.

The common-exposure network links banks with similar sovereign exposure profiles.

Similarity may indicate shared vulnerability to sovereign shocks, but it does not imply direct financial obligations between the banks.

The sovereign-country field is treated as an EBA coded exposure dimension. Later versions should map these codes to official labels using EBA metadata.

---

## Dashboard Limitations

The dashboard is a visual analytical interface.

It should not be used as:

- an investment recommendation system;
- a bank rating tool;
- a supervisory decision tool;
- a production monitoring system.

The dashboard depends on the latest generated DuckDB database.

---

## Reporting Limitations

The Financial Stability Brief is generated automatically from the database.

It is a reproducible reporting artefact, but it does not replace expert judgement.

The HTML report is intentionally lightweight and dependency-free.

---

## Deployment Limitations

A public Streamlit deployment should use a prepared demo database.

Rebuilding all raw data during deployment is not recommended because:

- public endpoints may change;
- downloads may be slow;
- API limits may apply;
- Streamlit Cloud resources are limited;
- deployment startup should be fast.

---

## Recommended Interpretation

The project is best described as:

```text
a public-data macroprudential stress-testing and systemic-risk monitoring prototype
```

It should not be described as:

```text
an official ECB model
an EBA stress-test replica
a supervisory rating model
a causal credit-risk model
a direct contagion model
```