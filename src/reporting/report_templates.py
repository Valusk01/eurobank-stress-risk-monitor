"""
Markdown templates for automated financial stability reporting.
"""

from __future__ import annotations

FINANCIAL_STABILITY_BRIEF_TEMPLATE = """# EuroBank Financial Stability Brief

Generated automatically from the EuroBank Stress & Systemic Risk Monitor.

## Executive Summary

This brief summarises public-data indicators for European banks using:

- EBA Transparency Exercise data;
- ECB financial-condition data;
- Eurostat macroeconomic indicators;
- GLEIF LEI reference data.

The framework combines bank vulnerability indicators, stress-test simulations,
capital-impact estimates, and common-exposure network metrics.

The analysis is based only on free public data. Results are analytical
estimates and should not be interpreted as official ECB, EBA, or supervisory
outputs.

---

## Portfolio Snapshot

| Metric | Value |
|---|---:|
| Number of banks | {number_of_banks} |
| Average vulnerability score | {average_vulnerability_score} |
| Maximum vulnerability score | {maximum_vulnerability_score} |
| Average CET1 ratio | {average_cet1_ratio} |
| Average leverage ratio | {average_leverage_ratio} |
| Average NPL proxy ratio | {average_npl_proxy_ratio} |

---

## Top Vulnerable Banks

{top_vulnerable_banks_table}

---

## Stress Scenario Summary

{scenario_summary_table}

### Interpretation

The baseline scenario applies no incremental shock and therefore produces zero
incremental capital impact.

The adverse and severe adverse scenarios use the pooled OLS stress model to
estimate incremental changes in the public-data NPL proxy. These projected
changes are then translated into simplified capital-impact estimates.

---

## Network Summary

{network_summary_table}

The network layer contains two views:

1. **Bank-sovereign network**: direct links between banks and sovereign exposure
   buckets.
2. **Common-exposure network**: bank-to-bank links based on similarity of
   sovereign exposure profiles.

The common-exposure network does not represent direct interbank contagion.

---

## Top Network Nodes

{top_network_nodes_table}

---

## Key Caveats

- The EBA public panel is short.
- The NPL variable is a public-data proxy, not an official NPL ratio.
- Scenario results are simplified and do not include income, provisions,
  management actions, or multi-year balance-sheet projections.
- The network module captures common exposures, not direct interbank lending or
  counterparty contagion.
- The model does not use confidential supervisory microdata.

---

## Suggested Use

This report is best interpreted as a portfolio-grade public-data monitoring
brief. It is suitable for demonstrating data engineering, macro-financial
analysis, stress-testing logic, visualization, and reproducible reporting.
"""
