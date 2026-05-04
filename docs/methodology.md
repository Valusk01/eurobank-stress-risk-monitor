# Methodology

## Overview

The EuroBank Stress & Systemic Risk Monitor is a public-data analytical framework for European bank monitoring.

The project follows this pipeline:

```text
public data sources
→ raw data storage
→ cleaned analytical panels
→ feature engineering
→ econometric model
→ scenario simulation
→ network analysis
→ dashboard and reporting
```

The purpose is to demonstrate a transparent and reproducible approach to macroprudential analysis using only public data.

---

## Data Sources

The project uses four public source families.

| Source | Use |
|---|---|
| EBA Transparency Exercise | Bank-level supervisory-style public data |
| ECB Data Portal | Monetary-policy and financial-condition data |
| Eurostat | Country-level macroeconomic indicators |
| GLEIF | LEI-to-entity-name reference mapping |

No paid commercial data are used.

---

## Data Processing Methodology

### EBA Bank Panel

The EBA files are processed into long-form analytical tables.

The main bank-level table is:

```text
bank_panel
```

Its grain is:

```text
one row = one bank + one reporting period + one EBA item + one amount
```

The bank master table is:

```text
banks
```

It contains:

- LEI code;
- country code;
- first observed date;
- last observed date.

### EBA Sovereign Exposure Panel

The sovereign exposure table is:

```text
exposure_panel
```

Its grain is:

```text
one row = one bank + one reporting period + one sovereign exposure bucket + one amount
```

This table is used for:

- sovereign exposure concentration;
- bank-sovereign network analysis;
- common-exposure network analysis.

### Macro Panel

Eurostat datasets are transformed into a country-level macro panel and refined macro indicators.

The final macro indicator table includes:

- real GDP growth proxy;
- unemployment rate;
- inflation rate;
- house price growth;
- government debt-to-GDP proxy;
- macro country risk score.

### Financial Conditions

ECB Data Portal series are used to create financial-condition indicators.

The main monetary-policy variable used in the econometric model is:

```text
deposit_facility_rate_lag
```

The ECB main refinancing rate is retained in the data layer but excluded from the baseline regression because including both policy rates created severe multicollinearity.

---

## Feature Engineering Methodology

### Bank Indicators

The bank indicator layer extracts EBA key metrics such as:

- CET1 capital;
- total capital;
- total risk exposure amount;
- CET1 ratio;
- Tier 1 ratio;
- total capital ratio;
- leverage exposure measure;
- leverage ratio;
- RWA density.

### Credit-Quality Proxy

The project builds a public-data credit-quality proxy:

```text
npl_proxy_ratio
```

It is calculated from EBA credit-risk rows associated with terms such as:

- non-performing;
- NPL;
- NPE;
- default;
- defaulted;
- impaired;
- Stage 3.

This is not an official NPL ratio.

### Sovereign Concentration

The sovereign indicator layer calculates:

- total sovereign exposure;
- largest sovereign exposure;
- top sovereign share;
- sovereign exposure HHI;
- number of sovereign exposure counterparties.

### Macro Risk

Macro indicators are converted into percentile-based risk scores.

The final macro-risk score combines:

- low GDP growth risk;
- high unemployment risk;
- inflation deviation risk;
- weak house-price growth risk;
- high government debt risk.

Where country macro data are incomplete, the project uses transparent imputation rules and records the imputation flag.

---

## Vulnerability Score Methodology

The vulnerability score is a relative 0-100 score.

It combines six components:

| Component | Weight |
|---|---:|
| Capital weakness | 25% |
| Leverage weakness | 15% |
| RWA density risk | 15% |
| Credit-quality risk | 20% |
| Sovereign concentration risk | 15% |
| Macro country risk | 10% |

The score is decomposable and transparent.

A higher score means higher relative vulnerability within the public-data sample.

The score is not an official supervisory rating.

---

## Econometric Stress Model Methodology

The baseline model links the public-data credit-quality proxy to bank-level and macro-financial indicators.

The dependent variable is:

```text
npl_proxy_ratio
```

The pooled OLS baseline uses:

- CET1 ratio;
- leverage ratio;
- RWA density;
- sovereign HHI;
- macro country risk score;
- ECB deposit facility rate.

The model is estimated using HC3 heteroskedasticity-robust standard errors.

A bank fixed-effects model is also estimated where feasible. It is used as a robustness check because the public panel is short.

---

## Scenario Methodology

The scenario engine estimates incremental changes in the NPL proxy.

The logic is:

```text
observed baseline NPL proxy
+ model-implied scenario delta
= projected scenario NPL proxy
```

The baseline scenario applies no shock and therefore has zero incremental capital impact.

The adverse and severe adverse scenarios apply shocks to:

- macro country risk;
- deposit facility rate;
- RWA density;
- sovereign HHI;
- CET1 ratio;
- leverage ratio.

---

## Capital Impact Methodology

The simplified capital impact is:

```text
capital_impact =
max(projected_npl_proxy_ratio - baseline_npl_proxy_ratio, 0)
× loss_given_npl_increase
```

The default loss assumption is:

```text
loss_given_npl_increase = 0.45
```

The post-stress CET1 ratio is:

```text
post_stress_cet1_ratio =
starting_cet1_ratio - capital_impact
```

The project calculates flags for:

- CET1 threshold breach;
- management buffer breach.

The thresholds are illustrative and not bank-specific regulatory requirements.

---

## Sensitivity Analysis

The sensitivity module recalculates capital impacts using alternative values of:

```text
loss_given_npl_increase
```

The default grid is:

```text
0.25, 0.35, 0.45, 0.55, 0.65
```

This allows the user to assess whether breach counts are sensitive to loss assumptions.

---

## Systemic-Risk Network Methodology

The network module builds two public-data network representations from EBA sovereign exposure data.

### Bank-Sovereign Exposure Network

The bank-sovereign network is a bipartite weighted network:

```text
bank node → sovereign exposure node
```

The edge weight is the positive sovereign exposure amount.

This network identifies:

- banks with large sovereign exposure footprints;
- central sovereign exposure buckets;
- exposure concentration structures.

### Common-Exposure Network

The common-exposure network is a bank-to-bank similarity network.

Two banks are connected when their sovereign exposure-share vectors are sufficiently similar.

The edge weight is cosine similarity.

The current similarity threshold is:

```text
0.75
```

This threshold keeps strong common-exposure relationships and removes weak, noisy links.

### Network Metrics

The module calculates:

- degree;
- weighted degree;
- degree centrality;
- PageRank;
- eigenvector centrality;
- betweenness centrality.

### Important Network Caveat

The network module does not model direct interbank contagion.

It captures common exposures and bank-sovereign links, not direct lending or counterparty obligations between banks.

---

## Reporting Methodology

The automated reporting layer queries the DuckDB analytical database and exports:

- Markdown Financial Stability Brief;
- HTML Financial Stability Brief;
- CSV supporting tables.

The report summarises:

- portfolio snapshot;
- top vulnerable banks;
- stress scenario results;
- network metrics;
- key limitations.

---

## Dashboard Methodology

The Streamlit dashboard reads from DuckDB, not raw files.

It provides:

- executive overview;
- bank screener;
- scenario simulator;
- systemic-risk network page;
- country macro-risk page;
- methodology page.

Bank names are mapped from LEIs using GLEIF public LEI data where available.
