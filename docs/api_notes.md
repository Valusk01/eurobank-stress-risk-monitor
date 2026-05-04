# API and Download Notes

## Purpose

This document defines how the project accesses approved public data sources.

The objective is to make raw-data ingestion reproducible, auditable, and easy to debug. Downloader modules should only download and store raw files. They should not clean, reshape, or interpret the data.

---

## EBA Access Notes

The European Banking Authority Transparency Exercise files are available as public downloadable files from the EBA website.

The first production pipeline uses the 2024 Transparency Exercise full database files.

Expected raw files:

```text
tr_cre.csv
tr_mrk.csv
tr_sov.csv
tr_oth.csv
SDD.xlsx
TR_Metadata.xlsx
```

Recommended storage location:

```text
data/raw/eba/transparency_2024/
```

### Role in the project

EBA files provide the bank-level layer of the project.

They will later be used for:

- bank identifiers;
- capital indicators;
- leverage indicators;
- risk exposure amounts;
- credit-risk exposures;
- asset-quality variables;
- sovereign exposures;
- bank-sovereign exposure networks;
- common-exposure network analysis.

### Important access note

The EBA data are public, but the EBA website may reject scripted downloads with `403 Forbidden`.

If direct Python downloads fail, use the official EBA webpage manually in a browser and download the files into:

```text
data/raw/eba/transparency_2024/
```

The manually downloaded files should be named exactly:

```text
tr_cre.csv
tr_mrk.csv
tr_sov.csv
tr_oth.csv
SDD.xlsx
TR_Metadata.xlsx
```

This manual fallback is acceptable because the data remain official, public, free, and reproducible. The limitation should be documented in the project.

### Implementation rule

EBA files should be stored exactly as downloaded. Do not clean them inside the downloader.

Cleaning belongs later in:

```text
src/data/build_bank_panel.py
src/data/build_exposure_panel.py
src/data/validation.py
```

---

## ECB Data Portal Access Notes

The ECB Data Portal provides statistical data through an SDMX REST API.

The general query structure is:

```text
https://data-api.ecb.europa.eu/service/data/{flowRef}/{key}?{parameters}
```

The first production pipeline uses selected financial-conditions series.

Initial series:

```text
FM/D.U2.EUR.4F.KR.MRR_FR.LEV
FM/D.U2.EUR.4F.KR.DFR.LEV
```

Recommended storage location:

```text
data/raw/ecb/financial_conditions/
```

Recommended HTTP header:

```text
Accept: text/csv
```

### Role in the project

ECB data will later feed the `financial_conditions` table.

Expected fields after later parsing:

```text
source_id
series_key
date
value
unit
frequency
reference_area
indicator
```

### Implementation rule

The downloader should store the raw ECB response. Parsing into tidy time-series format comes later.

---

## Eurostat API Access Notes

Eurostat provides multiple programmatic access options, including JSON-stat and SDMX APIs.

The first production pipeline uses SDMX 3.0 TSV downloads.

General URL pattern:

```text
https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/data/dataflow/ESTAT/{dataset}/1.0?format=tsv&compress=false
```

Initial datasets:

```text
nama_10_gdp
une_rt_a
prc_hicp_aind
prc_hpi_a
gov_10dd_edpt1
```

Recommended storage location:

```text
data/raw/eurostat/macro/
```

Expected raw filenames:

```text
nama_10_gdp.tsv
une_rt_a.tsv
prc_hicp_aind.tsv
prc_hpi_a.tsv
gov_10dd_edpt1.tsv
```

### Role in the project

Eurostat data will later feed the `country_macro` table.

Expected uses:

- GDP growth;
- unemployment;
- inflation;
- house prices;
- government debt;
- fiscal vulnerability controls;
- scenario calibration.

### Implementation rule

The downloader should store the raw TSV files unchanged. Parsing and filtering come later.

---

## Optional Climate Data Access Notes

Climate-risk analysis is relevant to the project but should not enter the first production pipeline.

Candidate public sources:

- NGFS public climate scenarios;
- Eurostat climate and environmental statistics;
- World Bank climate indicators;
- European Environment Agency indicators.

Recommended status:

```text
deferred extension
```

Reason:

Climate scenarios can support transition-risk or physical-risk analysis, but mapping them to bank-level stress-test impacts requires explicit assumptions about sectoral and geographical exposures. Those assumptions should be introduced only after the banking and macro-financial core is stable.

---

## Recommended Python Access Pattern

The data-access layer should use:

```text
src/data/source_registry.py
src/data/http_client.py
src/data/download_eba.py
src/data/download_ecb.py
src/data/download_eurostat.py
src/data/download_climate.py
```

The expected design is:

1. `source_registry.py` defines approved public sources.
2. `http_client.py` provides reusable download logic.
3. Source-specific modules call the reusable downloader.
4. Raw files are saved under `data/raw/`.
5. Each raw file receives a metadata sidecar.

---

## Retry, Caching, and Raw-Data Storage Principles

Downloader rules:

1. Never overwrite raw files unless `overwrite=True`.
2. Create metadata for every raw download.
3. Store raw files exactly as received.
4. Avoid parsing inside downloader modules.
5. Log every download attempt.
6. Use retries for temporary network failures.
7. Keep raw data files out of Git.
8. Keep metadata files out of Git unless there is a specific reason to version them.

---

## File Naming Conventions

Use stable, source-specific filenames.

Examples:

```text
data/raw/eba/transparency_2024/tr_sov.csv
data/raw/eba/transparency_2024/tr_oth.csv
data/raw/ecb/financial_conditions/main_refinancing_rate.csv
data/raw/ecb/financial_conditions/deposit_facility_rate.csv
data/raw/eurostat/macro/nama_10_gdp.tsv
data/raw/eurostat/macro/une_rt_a.tsv
```

Metadata sidecars should use this pattern:

```text
<filename>.metadata.json
```

Example:

```text
data/raw/eurostat/macro/nama_10_gdp.tsv.metadata.json
```

---

## Metadata Tracking

Each raw file should have metadata containing:

```text
source_id
url
status_code
response_headers
output_path
bytes_written
sha256
downloaded_at_utc
```

The SHA-256 hash allows the project to detect whether a raw file has changed.

This is important for reproducibility. If the same source URL later returns a different file, the hash will reveal that the raw data changed.

---

## Current Known Access Issues

### EBA

EBA public asset URLs may return:

```text
403 Forbidden
```

when accessed through Python. If this happens, use the manual browser-download fallback described above.

### Eurostat

The correct SDMX 3.0 full-dataset TSV pattern is:

```text
https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/data/dataflow/ESTAT/{dataset}/1.0?format=tsv&compress=false
```

Do not use:

```text
compress=true
```

for the current implementation.

### ECB

The ECB Data Portal should be queried with:

```text
Accept: text/csv
```

The raw response should be saved unchanged and parsed later.