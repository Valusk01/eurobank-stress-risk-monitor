# Changelog

All notable changes to this project are documented in this file.

The project follows a simple milestone-based changelog structure.

---

## [1.0.0] - 2026-05-02

### Added

- Initial portfolio-grade release of the EuroBank Stress & Systemic Risk Monitor.
- Public-data ingestion pipeline for EBA, ECB, Eurostat, and GLEIF data.
- Clean processed analytical tables in Parquet format.
- DuckDB analytical database.
- Bank-level capital, leverage, credit-quality, sovereign concentration, and macro-risk indicators.
- Decomposable vulnerability score.
- Pooled OLS macro-financial stress model with robust standard errors.
- Bank fixed-effects robustness model.
- Scenario engine with baseline, adverse, and severe adverse scenarios.
- Simplified capital-impact module.
- CET1 and management-buffer breach flags.
- Sensitivity analysis for loss assumptions.
- Bank-sovereign exposure network.
- Common sovereign-exposure similarity network.
- Network centrality metrics.
- Streamlit dashboard with:
  - executive overview;
  - bank screener;
  - stress scenarios;
  - systemic-risk network;
  - country macro-risk;
  - methodology page.
- Automated Financial Stability Brief generator.
- Markdown and HTML report exports.
- CSV supporting report tables.
- GLEIF LEI-to-name mapping.
- Full test suite with pytest.
- Code quality setup with Ruff, Black, and mypy.
- Documentation for methodology, data sources, limitations, reproducibility, and architecture.

### Changed

- Refined macro-risk indicators from broad Eurostat families into more interpretable macro variables.
- Refined credit-quality proxy logic.
- Replaced direct fitted baseline scenario logic with incremental scenario-delta logic.
- Removed main refinancing rate from the regression specification due to multicollinearity.
- Tightened common-exposure network similarity threshold to 0.75.

### Known Limitations

- The project uses public data only.
- The EBA panel is short.
- The NPL variable is a proxy, not an official NPL ratio.
- Scenario capital impact is simplified.
- Network analysis captures common exposures, not direct contagion.
- The model is not an official ECB, EBA, or supervisory model.