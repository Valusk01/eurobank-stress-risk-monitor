from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.charts import (  # noqa: E402
    scatter_vulnerability_vs_cet1,
    scenario_capital_chart,
    vulnerability_bar_chart,
)
from src.app.data_access import run_query  # noqa: E402

st.set_page_config(page_title="Executive Overview", layout="wide")

st.title("Executive Overview")

st.caption(
    "Portfolio-level view of bank vulnerability, stress results, "
    "and systemic-risk indicators."
)

summary = run_query("""
    SELECT
        COUNT(*) AS banks,
        ROUND(AVG(vulnerability_score), 2) AS avg_vulnerability_score,
        ROUND(MAX(vulnerability_score), 2) AS max_vulnerability_score,
        ROUND(AVG(cet1_ratio_transitional), 4) AS avg_cet1_ratio,
        ROUND(AVG(leverage_ratio_transitional), 4) AS avg_leverage_ratio,
        ROUND(AVG(npl_proxy_ratio), 5) AS avg_npl_proxy_ratio
    FROM vulnerability_scores
    """)

scenario_summary = run_query("""
    SELECT
        scenario_id,
        COUNT(*) AS banks,
        ROUND(AVG(capital_impact), 5) AS avg_capital_impact,
        ROUND(AVG(cet1_ratio_transitional), 5) AS avg_starting_cet1,
        ROUND(AVG(post_stress_cet1_ratio), 5) AS avg_post_stress_cet1,
        SUM(CASE WHEN breaches_cet1_threshold THEN 1 ELSE 0 END) AS cet1_breaches,
        SUM(CASE WHEN breaches_management_buffer THEN 1 ELSE 0 END)
            AS management_buffer_breaches
    FROM capital_impact_results
    GROUP BY scenario_id
    ORDER BY scenario_id
    """)

top_banks = run_query("""
    SELECT
        v.*,
        COALESCE(NULLIF(l.entity_name, ''), v.bank_id) AS bank_name_display
    FROM vulnerability_scores v
    LEFT JOIN lei_reference l
        ON v.lei_code = l.lei_code
    ORDER BY v.vulnerability_rank
    LIMIT 20
    """)

col1, col2, col3, col4 = st.columns(4)

if not summary.empty:
    row = summary.iloc[0]
    col1.metric("Banks", f"{int(row['banks'])}")
    col2.metric("Avg vulnerability score", f"{row['avg_vulnerability_score']:.2f}")
    col3.metric("Avg CET1 ratio", f"{row['avg_cet1_ratio']:.2%}")
    col4.metric("Avg NPL proxy", f"{row['avg_npl_proxy_ratio']:.2%}")

st.divider()

left, right = st.columns([1.2, 1])

with left:
    st.subheader("Top vulnerable banks")
    if not top_banks.empty:
        st.plotly_chart(vulnerability_bar_chart(top_banks), use_container_width=True)

with right:
    st.subheader("Scenario capital impact")
    if not scenario_summary.empty:
        st.plotly_chart(
            scenario_capital_chart(scenario_summary), use_container_width=True
        )
        st.dataframe(scenario_summary, use_container_width=True, hide_index=True)

st.divider()

st.subheader("Vulnerability versus CET1 ratio")
all_scores = run_query("SELECT * FROM vulnerability_scores")
if not all_scores.empty:
    st.plotly_chart(scatter_vulnerability_vs_cet1(all_scores), use_container_width=True)

st.warning(
    "Interpretation caveat: vulnerability scores and stress results are public-data "
    "analytical estimates, not official supervisory ratings."
)
