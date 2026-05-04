from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.data_access import get_available_scenarios, run_query  # noqa: E402

st.set_page_config(page_title="Stress Scenarios", layout="wide")

st.title("Stress Scenarios")

scenarios = get_available_scenarios()

selected_scenario = st.selectbox(
    "Scenario",
    options=scenarios,
    index=scenarios.index("severe_adverse") if "severe_adverse" in scenarios else 0,
)

scenario_definitions = run_query("""
    SELECT *
    FROM stress_scenarios
    ORDER BY scenario_id
    """)

st.subheader("Scenario definitions")
st.dataframe(scenario_definitions, use_container_width=True, hide_index=True)

summary = run_query(f"""
    SELECT
        scenario_id,
        COUNT(*) AS banks,
        ROUND(AVG(baseline_npl_proxy_ratio), 5) AS avg_baseline_npl_proxy,
        ROUND(AVG(projected_npl_proxy_ratio), 5) AS avg_projected_npl_proxy,
        ROUND(AVG(npl_proxy_increase), 5) AS avg_npl_increase,
        ROUND(AVG(capital_impact), 5) AS avg_capital_impact,
        ROUND(AVG(cet1_ratio_transitional), 5) AS avg_starting_cet1,
        ROUND(AVG(post_stress_cet1_ratio), 5) AS avg_post_stress_cet1,
        SUM(CASE WHEN breaches_cet1_threshold THEN 1 ELSE 0 END) AS cet1_breaches,
        SUM(CASE WHEN breaches_management_buffer THEN 1 ELSE 0 END)
            AS management_buffer_breaches
    FROM capital_impact_results
    WHERE scenario_id = '{selected_scenario}'
    GROUP BY scenario_id
    """)

st.subheader("Scenario summary")

if not summary.empty:
    row = summary.iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Banks", f"{int(row['banks'])}")
    col2.metric("Avg NPL increase", f"{row['avg_npl_increase']:.2%}")
    col3.metric("Avg capital impact", f"{row['avg_capital_impact']:.2%}")
    col4.metric(
        "Management buffer breaches", f"{int(row['management_buffer_breaches'])}"
    )

results = run_query(f"""
    SELECT
        c.scenario_id,
        c.bank_id,
        COALESCE(NULLIF(l.entity_name, ''), c.bank_id) AS bank_name,
        c.country_code,
        c.cet1_ratio_transitional,
        c.baseline_npl_proxy_ratio,
        c.projected_npl_proxy_ratio,
        c.npl_proxy_increase,
        c.capital_impact,
        c.post_stress_cet1_ratio,
        c.breaches_cet1_threshold,
        c.breaches_management_buffer
    FROM capital_impact_results c
    LEFT JOIN vulnerability_scores v
        ON c.bank_id = v.bank_id
    LEFT JOIN lei_reference l
        ON v.lei_code = l.lei_code
    WHERE c.scenario_id = '{selected_scenario}'
    ORDER BY c.capital_impact DESC
    """)

st.subheader("Most affected banks")

st.dataframe(results.head(50), use_container_width=True, hide_index=True)

if not results.empty:
    figure = px.bar(
        results.head(30),
        x="capital_impact",
        y="bank_name",
        color="country_code",
        orientation="h",
        hover_data=[
            "bank_id",
            "baseline_npl_proxy_ratio",
            "projected_npl_proxy_ratio",
            "post_stress_cet1_ratio",
            "breaches_management_buffer",
        ],
        title=f"Capital impact under {selected_scenario}",
    )
    figure.update_layout(yaxis={"categoryorder": "total ascending"}, height=650)
    st.plotly_chart(figure, use_container_width=True)

st.subheader("Sensitivity analysis")

sensitivity = run_query(f"""
    SELECT
        scenario_id,
        sensitivity_value AS loss_given_npl_increase,
        ROUND(AVG(capital_impact), 5) AS avg_capital_impact,
        ROUND(AVG(post_stress_cet1_ratio), 5) AS avg_post_stress_cet1,
        SUM(CASE WHEN breaches_cet1_threshold THEN 1 ELSE 0 END) AS cet1_breaches,
        SUM(CASE WHEN breaches_management_buffer THEN 1 ELSE 0 END)
            AS management_buffer_breaches
    FROM scenario_sensitivity_results
    WHERE scenario_id = '{selected_scenario}'
    GROUP BY scenario_id, sensitivity_value
    ORDER BY sensitivity_value
    """)

st.dataframe(sensitivity, use_container_width=True, hide_index=True)

if not sensitivity.empty:
    sensitivity_figure = px.line(
        sensitivity,
        x="loss_given_npl_increase",
        y="avg_post_stress_cet1",
        markers=True,
        title="Sensitivity of average post-stress CET1 to loss assumption",
    )
    st.plotly_chart(sensitivity_figure, use_container_width=True)
