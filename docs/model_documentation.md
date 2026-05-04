# Model Documentation

## Purpose

This document describes the econometric modelling layer of the EuroBank Stress & Systemic Risk Monitor.

The model estimates a transparent public-data relationship between bank credit-quality conditions and selected bank, sovereign, macroeconomic, and monetary-policy indicators.

It is a public-data baseline stress model, not an official supervisory model.

---

## Model Outputs

The model layer produces:

| Output | Description |
|---|---|
| `stress_model_panel.parquet` | Bank-date modelling panel |
| `pooled_ols_coefficients.parquet` | Pooled OLS coefficients |
| `pooled_ols_diagnostics.parquet` | Pooled OLS diagnostics |
| `pooled_ols_vif.parquet` | Variance inflation factors |
| `fixed_effects_coefficients.parquet` | Bank fixed-effects coefficients |
| `fixed_effects_diagnostics.parquet` | Fixed-effects diagnostics |
| `stress_model_predictions.parquet` | Pooled OLS fitted values and residuals |

All tables are loaded into DuckDB.

---

## Model Panel

The model panel has this grain:

```text
one row per bank per reference date
```

It combines:

- bank indicators;
- credit-quality indicators;
- sovereign concentration indicators;
- macro indicators;
- financial-condition variables.

---

## Dependent Variable

The dependent variable is:

```text
npl_proxy_ratio
```

It is calculated as:

```text
nonperforming_proxy_amount / total_credit_template_amount
```

The numerator is based on EBA credit-risk rows whose labels or status fields suggest:

- non-performing;
- NPL;
- NPE;
- default;
- defaulted;
- impaired;
- Stage 3.

This variable is not an official NPL ratio.

---

## Pooled OLS Baseline

The baseline model is:

```text
npl_proxy_ratio_{i,t}
=
alpha
+ beta_1 CET1_{i,t}
+ beta_2 Leverage_{i,t}
+ beta_3 RWA_Density_{i,t}
+ beta_4 Sovereign_HHI_{i,t}
+ beta_5 MacroRisk_{c,t}
+ beta_6 DepositFacilityRate_t
+ epsilon_{i,t}
```

Where:

- `i` indexes banks;
- `c` indexes countries;
- `t` indexes reference dates.

The model is estimated using pooled OLS with HC3 heteroskedasticity-robust standard errors.

---

## Explanatory Variables

| Variable | Meaning |
|---|---|
| `cet1_ratio_transitional` | CET1 ratio |
| `leverage_ratio_transitional` | Leverage ratio |
| `rwa_density` | Total risk exposure amount divided by leverage exposure measure |
| `sovereign_hhi` | Sovereign exposure concentration |
| `macro_country_risk_score` | Country-level macro-risk score |
| `deposit_facility_rate_lag` | ECB deposit facility rate matched to bank reference date |

---

## Policy-Rate Selection

The project initially tested both:

- ECB main refinancing rate;
- ECB deposit facility rate.

Including both created severe multicollinearity because ECB policy rates move closely together.

The final baseline retains:

```text
deposit_facility_rate_lag
```

and excludes:

```text
main_refinancing_rate_lag
```

from the regression specification.

The main refinancing rate remains available in the data layer.

---

## Fixed-Effects Model

The bank fixed-effects model is:

```text
npl_proxy_ratio_{i,t}
=
alpha_i
+ beta_1 CET1_{i,t}
+ beta_2 Leverage_{i,t}
+ beta_3 RWA_Density_{i,t}
+ beta_4 Sovereign_HHI_{i,t}
+ beta_5 DepositFacilityRate_t
+ epsilon_{i,t}
```

The fixed-effects model excludes `macro_country_risk_score` because country-level macro variables have limited within-bank variation in the short panel.

The fixed-effects specification is a robustness check, not the main model.

---

## Diagnostics

The model layer reports:

- number of observations;
- R-squared;
- adjusted R-squared for pooled OLS;
- residual mean;
- residual standard deviation;
- residual minimum and maximum;
- coefficient standard errors;
- p-values;
- variance inflation factors.

---

## Current Interpretation

The pooled OLS model explains a modest share of variation in the public-data credit-quality proxy.

This is expected because:

- the panel is short;
- the dependent variable is a proxy;
- public data do not include granular supervisory risk drivers;
- macro variables have limited time variation;
- confidential supervisory variables are unavailable.

The model is useful as a transparent baseline for scenario simulation, not as a final causal model.

---

## Use in Scenario Analysis

The scenario engine uses the pooled OLS model to estimate incremental changes in `npl_proxy_ratio`.

It does not replace the observed baseline NPL proxy with the fitted value.

Instead, it applies:

```text
projected_npl_proxy_ratio =
observed_baseline_npl_proxy_ratio
+ model_implied_scenario_delta
```

This prevents artificial baseline losses caused by model-fitting errors.

---

## Model Limitations

Important limitations:

1. The panel is short.
2. The dependent variable is a public-data proxy.
3. The model does not include confidential supervisory microdata.
4. The model does not include bank-specific business-model controls.
5. Macro variables are simplified.
6. Some residual multicollinearity remains.
7. Coefficients are associations, not causal effects.
8. The fixed-effects model has limited time variation.

---

## Recommended Description

Use this wording:

```text
transparent public-data baseline macro-financial stress model
```

Avoid this wording:

```text
official ECB stress-test model
supervisory credit-risk model
causal default model
```