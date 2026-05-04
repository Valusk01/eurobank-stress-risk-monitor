"""
Analytical database schema definitions.

The project uses Parquet files as the primary processed-data artefacts and
DuckDB as the analytical query layer. DuckDB tables are created from Parquet
outputs.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AnalyticalTable:
    """
    Definition of a processed analytical table.
    """

    table_name: str
    parquet_filename: str
    description: str

    def parquet_path(self, processed_data_dir: Path) -> Path:
        """
        Return the expected Parquet path for this table.
        """
        return processed_data_dir / self.parquet_filename


ANALYTICAL_TABLES: tuple[AnalyticalTable, ...] = (
    AnalyticalTable(
        table_name="banks",
        parquet_filename="banks.parquet",
        description="Bank master table.",
    ),
    AnalyticalTable(
        table_name="bank_panel",
        parquet_filename="bank_panel.parquet",
        description="Long-form bank metrics from EBA templates.",
    ),
    AnalyticalTable(
        table_name="exposure_panel",
        parquet_filename="exposure_panel.parquet",
        description="Long-form sovereign exposure panel.",
    ),
    AnalyticalTable(
        table_name="macro_panel",
        parquet_filename="macro_panel.parquet",
        description="Long-form Eurostat macroeconomic panel.",
    ),
    AnalyticalTable(
        table_name="financial_conditions",
        parquet_filename="financial_conditions.parquet",
        description="ECB financial-conditions time-series panel.",
    ),
    AnalyticalTable(
        table_name="bank_indicators",
        parquet_filename="bank_indicators.parquet",
        description="Bank-level capital, leverage, and RWA indicators.",
    ),
    AnalyticalTable(
        table_name="credit_quality_indicators",
        parquet_filename="credit_quality_indicators.parquet",
        description="Credit-quality proxy indicators derived from EBA credit data.",
    ),
    AnalyticalTable(
        table_name="sovereign_indicators",
        parquet_filename="sovereign_indicators.parquet",
        description="Bank-level sovereign exposure concentration indicators.",
    ),
    AnalyticalTable(
        table_name="macro_indicators",
        parquet_filename="macro_indicators.parquet",
        description="Country-level macro-risk indicators.",
    ),
    AnalyticalTable(
        table_name="vulnerability_scores",
        parquet_filename="vulnerability_scores.parquet",
        description="Transparent decomposable bank vulnerability scores.",
    ),
    AnalyticalTable(
        table_name="stress_model_panel",
        parquet_filename="stress_model_panel.parquet",
        description="Bank-quarter modelling panel for stress-testing regressions.",
    ),
    AnalyticalTable(
        table_name="pooled_ols_coefficients",
        parquet_filename="pooled_ols_coefficients.parquet",
        description="Pooled OLS coefficient estimates with robust standard errors.",
    ),
    AnalyticalTable(
        table_name="pooled_ols_diagnostics",
        parquet_filename="pooled_ols_diagnostics.parquet",
        description="Diagnostics for the pooled OLS baseline model.",
    ),
    AnalyticalTable(
        table_name="fixed_effects_coefficients",
        parquet_filename="fixed_effects_coefficients.parquet",
        description="Entity fixed-effects coefficient estimates where feasible.",
    ),
    AnalyticalTable(
        table_name="fixed_effects_diagnostics",
        parquet_filename="fixed_effects_diagnostics.parquet",
        description="Diagnostics for the fixed-effects model.",
    ),
    AnalyticalTable(
        table_name="stress_model_predictions",
        parquet_filename="stress_model_predictions.parquet",
        description="Fitted values and residuals from the baseline stress model.",
    ),
    AnalyticalTable(
        table_name="pooled_ols_vif",
        parquet_filename="pooled_ols_vif.parquet",
        description="Variance inflation factors for pooled OLS regressors.",
    ),
    AnalyticalTable(
        table_name="stress_scenarios",
        parquet_filename="stress_scenarios.parquet",
        description="Baseline, adverse, and severe adverse scenario definitions.",
    ),
    AnalyticalTable(
        table_name="scenario_results",
        parquet_filename="scenario_results.parquet",
        description="Scenario-level projected credit-quality outcomes.",
    ),
    AnalyticalTable(
        table_name="capital_impact_results",
        parquet_filename="capital_impact_results.parquet",
        description="Scenario-level capital impact and CET1 breach results.",
    ),
    AnalyticalTable(
        table_name="scenario_sensitivity_results",
        parquet_filename="scenario_sensitivity_results.parquet",
        description="Capital-impact sensitivity results under alternative assumptions.",
    ),
    AnalyticalTable(
        table_name="bank_sovereign_edges",
        parquet_filename="bank_sovereign_edges.parquet",
        description="Bank-sovereign exposure network edge table.",
    ),
    AnalyticalTable(
        table_name="common_exposure_edges",
        parquet_filename="common_exposure_edges.parquet",
        description="Bank-to-bank common sovereign exposure similarity edges.",
    ),
    AnalyticalTable(
        table_name="network_nodes",
        parquet_filename="network_nodes.parquet",
        description="Node table for bank-sovereign and common-exposure networks.",
    ),
    AnalyticalTable(
        table_name="network_metrics",
        parquet_filename="network_metrics.parquet",
        description="Node-level centrality and network metrics.",
    ),
    AnalyticalTable(
        table_name="lei_reference",
        parquet_filename="lei_reference.parquet",
        description="LEI-to-entity-name reference table from the public GLEIF API.",
    ),
)
