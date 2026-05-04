# Data Sources

## Purpose

This document records the public data sources used in the EuroBank Stress & Systemic Risk Monitor.

The project uses only free and publicly available data.

---

## Source Summary

| Source | Use | Cost |
|---|---|---|
| EBA Transparency Exercise | Bank-level data | Free |
| ECB Data Portal | Monetary-policy / financial-condition data | Free |
| Eurostat | Macroeconomic indicators | Free |
| GLEIF | LEI reference data and legal entity names | Free |

No paid data sources are used.

---

## European Banking Authority Transparency Exercise

### Source

Provider:

```text
European Banking Authority
```

Main use:

- capital indicators;
- leverage indicators;
- risk exposure amounts;
- credit-risk data;
- sovereign exposures;
- bank-level public supervisory-style data.

### Project Files

The project uses EBA Transparency Exercise CSV files such as:

```text
tr_oth.csv
tr_sov.csv
tr_cre.csv
```

### Analytical Use

| File | Project use |
|---|---|
| `tr_oth.csv` | Bank indicators, capital, leverage, key metrics |
| `tr_sov.csv` | Sovereign exposure panel and network analysis |
| `tr_cre.csv` | Credit-quality proxy and NPL proxy |

### Important Notes

The EBA Transparency Exercise provides public bank-by-bank data. It does not provide confidential supervisory microdata.

The data include supervisory-style reporting templates but must be interpreted carefully.

### Limitations

- short reporting history;
- complex template structure;
- some dimensions use coded values;
- sovereign-country codes require metadata mapping for full interpretation;
- not all values map directly to simple accounting ratios.

---

## ECB Data Portal

### Source

Provider:

```text
European Central Bank
```

Main use:

- monetary-policy variables;
- financial-condition indicators.

### Project Use

The project uses ECB time series such as:

- main refinancing operations rate;
- deposit facility rate.

The baseline econometric model uses:

```text
deposit_facility_rate_lag
```

The main refinancing rate is retained in the data layer but excluded from the regression because of multicollinearity with the deposit facility rate.

### API

The ECB Data Portal provides programmatic access through RESTful web services.

### Limitations

- policy rates are common time-series variables and have limited cross-sectional variation;
- multiple policy rates are highly correlated;
- careful variable selection is required to avoid multicollinearity.

---

## Eurostat

### Source

Provider:

```text
Eurostat
```

Main use:

- country macroeconomic indicators;
- macro-risk score.

### Project Dataset Families

The project uses Eurostat datasets covering:

- national accounts;
- unemployment;
- inflation;
- house prices;
- government finance.

### Final Macro Variables

The macro indicator layer creates:

- real GDP growth proxy;
- unemployment rate;
- inflation rate;
- house price growth;
- government debt-to-GDP proxy;
- macro country risk score.

### API

Eurostat provides public API access, including SDMX API services.

### Limitations

- datasets have complex dimensions;
- frequency and coverage differ by country;
- some countries may have missing observations;
- some values require filtering or transformation;
- a small number of country-level values may be imputed using transparent fallback rules.

---

## GLEIF LEI Data

### Source

Provider:

```text
Global Legal Entity Identifier Foundation
```

Main use:

- map LEI codes to legal entity names;
- improve dashboard readability.

### Project Output

GLEIF data are transformed into:

```text
lei_reference
```

This table contains:

- LEI code;
- entity name;
- legal jurisdiction;
- entity status;
- registration status;
- lookup success flag.

### Limitations

Some EBA identifiers may not resolve through GLEIF because they may be:

- placeholder identifiers;
- malformed identifiers;
- non-current LEIs;
- legacy codes;
- internal reporting codes.

When a lookup fails, the project falls back to showing the LEI code.

---

## Excluded Data Sources

The project deliberately excludes paid or proprietary sources such as:

- Bloomberg;
- Refinitiv;
- Haver Analytics;
- Capital IQ;
- Orbis;
- BankFocus;
- Moody's Analytics;
- S&P Global Market Intelligence.

This keeps the project reproducible and accessible.

---

## Data Storage Policy

Raw data are stored in:

```text
data/raw/
```

Processed data are stored in:

```text
data/processed/
```

The main analytical database is:

```text
data/processed/eurobank_monitor.duckdb
```

Raw data should generally not be committed to GitHub.

For deployment, a prepared lightweight analytical database may be committed if file size is acceptable.

---

## Legal and Usage Notes

Users should consult the original data providers’ terms and conditions before redistributing public data.

This project is for educational, analytical, and portfolio purposes.

It does not claim ownership of source data.