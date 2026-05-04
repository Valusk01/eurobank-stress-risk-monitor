# Scenario Assumptions

## Purpose

This document describes the baseline, adverse, and severe adverse scenarios implemented in the scenario engine.

The scenarios are illustrative public-data stress simulations.

They are not official ECB, EBA, or supervisory stress-test scenarios.

---

## Scenario Engine Logic

The scenario engine uses the pooled OLS model to estimate incremental changes in:

```text
npl_proxy_ratio
```

The logic is:

```text
observed baseline NPL proxy
+ model-implied scenario delta
= projected NPL proxy
```

The model is used to estimate the scenario change, not to overwrite the observed baseline value.

---

## Baseline Scenario

The baseline scenario applies no additional shocks.

| Variable | Shock |
|---|---:|
| Macro country risk score | 0.00 |
| ECB deposit facility rate | 0.00 |
| RWA density | 0.00 |
| Sovereign HHI | 0.00 |
| CET1 ratio | 0.00 |
| Leverage ratio | 0.00 |

The projected NPL proxy ratio is set equal to the observed latest baseline NPL proxy ratio.

Therefore:

```text
baseline NPL increase = 0
baseline capital impact = 0
```

---

## Adverse Scenario

The adverse scenario applies moderate macro-financial deterioration.

| Variable | Shock |
|---|---:|
| Macro country risk score | +0.15 |
| ECB deposit facility rate | +1.00 percentage point |
| RWA density | +0.05 |
| Sovereign HHI | +0.05 |
| CET1 ratio | -0.01 |
| Leverage ratio | -0.005 |

Interpretation:

- macroeconomic conditions deteriorate;
- the policy-rate environment tightens;
- risk-weighted asset intensity increases;
- sovereign exposure concentration increases;
- capital and leverage buffers weaken.

---

## Severe Adverse Scenario

The severe adverse scenario applies stronger deterioration.

| Variable | Shock |
|---|---:|
| Macro country risk score | +0.25 |
| ECB deposit facility rate | +2.00 percentage points |
| RWA density | +0.10 |
| Sovereign HHI | +0.10 |
| CET1 ratio | -0.02 |
| Leverage ratio | -0.01 |

The severe adverse scenario is used for ranking vulnerable banks and identifying management-buffer breaches.

---

## Capital-Impact Formula

The simplified capital impact is:

```text
capital_impact =
max(projected_npl_proxy_ratio - baseline_npl_proxy_ratio, 0)
× loss_given_npl_increase
```

The default assumption is:

```text
loss_given_npl_increase = 0.45
```

This means that 45% of the incremental NPL proxy deterioration is translated into CET1 impact.

This is a simplified public-data assumption, not a regulatory provisioning model.

---

## CET1 Thresholds

The scenario engine calculates two flags.

| Flag | Threshold |
|---|---:|
| CET1 threshold breach | 8.0% |
| Management buffer breach | 10.5% |

These thresholds are illustrative and not bank-specific regulatory requirements.

---

## Sensitivity Analysis

The sensitivity module reruns the capital-impact calculation with:

```text
loss_given_npl_increase = 0.25
loss_given_npl_increase = 0.35
loss_given_npl_increase = 0.45
loss_given_npl_increase = 0.55
loss_given_npl_increase = 0.65
```

This shows how sensitive capital impacts and breach counts are to the loss assumption.

---

## Scenario Output Tables

The scenario engine produces:

| Table | Description |
|---|---|
| `stress_scenarios` | Scenario definitions |
| `scenario_results` | Projected NPL proxy results |
| `capital_impact_results` | Capital impact and breach results |
| `scenario_sensitivity_results` | Sensitivity results |

---

## Interpretation

The scenario outputs are best interpreted as a transparent screening tool.

They help identify:

- banks with larger model-implied NPL deterioration;
- banks with lower post-stress CET1 ratios;
- countries or banks with higher sensitivity to the simplified adverse scenarios;
- cases where management-buffer thresholds are breached.

---

## Limitations

The scenario engine does not include:

- multi-year macroeconomic paths;
- interest income projection;
- operating profit;
- provision coverage dynamics;
- tax effects;
- risk-weight migration;
- management actions;
- bank-specific capital requirements;
- sectoral credit exposures;
- granular loan-level data.

The scenario engine is therefore not a full supervisory stress-test engine.