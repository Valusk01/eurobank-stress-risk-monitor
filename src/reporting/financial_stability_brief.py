"""
Automated Financial Stability Brief generator.

The report is generated from the analytical DuckDB database and exported as:

- Markdown;
- HTML;
- CSV supporting tables.

The objective is to create a portfolio-grade final reporting artefact that
summarises the project results in a clear and reproducible way.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from src.config import get_settings
from src.reporting.export import (
    dataframe_to_markdown,
    export_table,
    write_html_report,
    write_markdown_report,
)
from src.reporting.report_templates import FINANCIAL_STABILITY_BRIEF_TEMPLATE
from src.utils.logging import get_logger

logger = get_logger(__name__)


def _query(sql: str, *, database_path: Path) -> pd.DataFrame:
    """
    Execute a SQL query against the analytical DuckDB database.
    """
    with duckdb.connect(str(database_path), read_only=True) as connection:
        return connection.execute(sql).fetchdf()


def _format_ratio(value: float | int | None) -> str:
    """
    Format decimal ratio as percentage string.
    """
    if value is None or pd.isna(value):
        return "n/a"

    return f"{float(value):.2%}"


def _format_number(value: float | int | None, *, decimals: int = 2) -> str:
    """
    Format numeric value.
    """
    if value is None or pd.isna(value):
        return "n/a"

    return f"{float(value):,.{decimals}f}"


def build_portfolio_snapshot(*, database_path: Path) -> dict[str, str]:
    """
    Build portfolio-level summary metrics.
    """
    summary = _query(
        """
        SELECT
            COUNT(*) AS number_of_banks,
            AVG(vulnerability_score) AS average_vulnerability_score,
            MAX(vulnerability_score) AS maximum_vulnerability_score,
            AVG(cet1_ratio_transitional) AS average_cet1_ratio,
            AVG(leverage_ratio_transitional) AS average_leverage_ratio,
            AVG(npl_proxy_ratio) AS average_npl_proxy_ratio
        FROM vulnerability_scores
        """,
        database_path=database_path,
    )

    row = summary.iloc[0]

    return {
        "number_of_banks": f"{int(row['number_of_banks'])}",
        "average_vulnerability_score": _format_number(
            row["average_vulnerability_score"],
            decimals=2,
        ),
        "maximum_vulnerability_score": _format_number(
            row["maximum_vulnerability_score"],
            decimals=2,
        ),
        "average_cet1_ratio": _format_ratio(row["average_cet1_ratio"]),
        "average_leverage_ratio": _format_ratio(row["average_leverage_ratio"]),
        "average_npl_proxy_ratio": _format_ratio(row["average_npl_proxy_ratio"]),
    }


def build_top_vulnerable_banks(*, database_path: Path, limit: int = 15) -> pd.DataFrame:
    """
    Build top vulnerable banks table.
    """
    return _query(
        f"""
        SELECT
            v.vulnerability_rank,
            COALESCE(NULLIF(l.entity_name, ''), v.bank_id) AS bank_name,
            v.bank_id,
            v.country_code,
            ROUND(v.vulnerability_score, 2) AS vulnerability_score,
            ROUND(v.cet1_ratio_transitional, 4) AS cet1_ratio,
            ROUND(v.leverage_ratio_transitional, 4) AS leverage_ratio,
            ROUND(v.npl_proxy_ratio, 5) AS npl_proxy_ratio,
            ROUND(v.sovereign_hhi, 4) AS sovereign_hhi,
            ROUND(v.macro_country_risk_score, 4) AS macro_risk
        FROM vulnerability_scores v
        LEFT JOIN lei_reference l
            ON v.lei_code = l.lei_code
        ORDER BY v.vulnerability_rank
        LIMIT {limit}
        """,
        database_path=database_path,
    )


def build_scenario_summary(*, database_path: Path) -> pd.DataFrame:
    """
    Build scenario-level capital impact summary.
    """
    return _query(
        """
        SELECT
            scenario_id,
            COUNT(*) AS banks,
            ROUND(AVG(baseline_npl_proxy_ratio), 5) AS avg_baseline_npl_proxy,
            ROUND(AVG(projected_npl_proxy_ratio), 5) AS avg_projected_npl_proxy,
            ROUND(AVG(npl_proxy_increase), 5) AS avg_npl_increase,
            ROUND(AVG(capital_impact), 5) AS avg_capital_impact,
            ROUND(AVG(cet1_ratio_transitional), 5) AS avg_starting_cet1,
            ROUND(AVG(post_stress_cet1_ratio), 5) AS avg_post_stress_cet1,
            SUM(CASE WHEN breaches_cet1_threshold THEN 1 ELSE 0 END)
                AS cet1_breaches,
            SUM(CASE WHEN breaches_management_buffer THEN 1 ELSE 0 END)
                AS management_buffer_breaches
        FROM capital_impact_results
        GROUP BY scenario_id
        ORDER BY scenario_id
        """,
        database_path=database_path,
    )


def build_network_summary(*, database_path: Path) -> pd.DataFrame:
    """
    Build network summary table.
    """
    return _query(
        """
        SELECT
            network_type,
            MAX(number_of_nodes) AS number_of_nodes,
            MAX(number_of_edges) AS number_of_edges,
            ROUND(MAX(density), 6) AS density
        FROM network_metrics
        GROUP BY network_type
        ORDER BY network_type
        """,
        database_path=database_path,
    )


def build_top_network_nodes(*, database_path: Path, limit: int = 15) -> pd.DataFrame:
    """
    Build top common-exposure network nodes.
    """
    return _query(
        f"""
        SELECT
            CASE
                WHEN m.node_type = 'bank'
                THEN COALESCE(NULLIF(l.entity_name, ''), m.node_id)
                ELSE m.node_id
            END AS node_label,
            m.node_id,
            m.country_code,
            m.node_type,
            ROUND(m.pagerank, 6) AS pagerank,
            ROUND(m.weighted_degree, 2) AS weighted_degree,
            ROUND(m.degree_centrality, 6) AS degree_centrality
        FROM network_metrics m
        LEFT JOIN lei_reference l
            ON REPLACE(m.node_id, 'BANK_', '') = l.lei_code
        WHERE m.network_type = 'common_exposure'
          AND m.node_type = 'bank'
        ORDER BY m.pagerank DESC
        LIMIT {limit}
        """,
        database_path=database_path,
    )


def generate_financial_stability_brief(
    *,
    database_path: Path | None = None,
    reports_dir: Path | None = None,
    tables_dir: Path | None = None,
) -> dict[str, Path]:
    """
    Generate the Financial Stability Brief and supporting tables.

    Returns
    -------
    dict[str, Path]
        Output artefact paths.
    """
    settings = get_settings()
    db_path = database_path or settings.database_path
    report_output_dir = reports_dir or settings.reports_dir
    table_output_dir = tables_dir or settings.tables_dir

    snapshot = build_portfolio_snapshot(database_path=db_path)
    top_banks = build_top_vulnerable_banks(database_path=db_path)
    scenario_summary = build_scenario_summary(database_path=db_path)
    network_summary = build_network_summary(database_path=db_path)
    top_network_nodes = build_top_network_nodes(database_path=db_path)

    top_banks_path = export_table(
        top_banks,
        table_output_dir / "top_vulnerable_banks.csv",
    )
    scenario_summary_path = export_table(
        scenario_summary,
        table_output_dir / "scenario_summary.csv",
    )
    network_summary_path = export_table(
        network_summary,
        table_output_dir / "network_summary.csv",
    )
    top_network_nodes_path = export_table(
        top_network_nodes,
        table_output_dir / "top_network_nodes.csv",
    )

    report_content = FINANCIAL_STABILITY_BRIEF_TEMPLATE.format(
        **snapshot,
        top_vulnerable_banks_table=dataframe_to_markdown(top_banks, max_rows=15),
        scenario_summary_table=dataframe_to_markdown(scenario_summary, max_rows=10),
        network_summary_table=dataframe_to_markdown(network_summary, max_rows=10),
        top_network_nodes_table=dataframe_to_markdown(
            top_network_nodes,
            max_rows=15,
        ),
    )

    markdown_path = write_markdown_report(
        report_content,
        report_output_dir / "financial_stability_brief.md",
    )

    html_path = write_html_report(
        report_content,
        report_output_dir / "financial_stability_brief.html",
    )

    logger.info("Wrote financial stability brief to %s", markdown_path)
    logger.info("Wrote financial stability brief HTML to %s", html_path)

    return {
        "markdown_report": markdown_path,
        "html_report": html_path,
        "top_vulnerable_banks": top_banks_path,
        "scenario_summary": scenario_summary_path,
        "network_summary": network_summary_path,
        "top_network_nodes": top_network_nodes_path,
    }


if __name__ == "__main__":
    generate_financial_stability_brief()
