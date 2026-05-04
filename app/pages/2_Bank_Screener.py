from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.charts import scatter_vulnerability_vs_cet1  # noqa: E402
from src.app.data_access import get_available_countries, run_query  # noqa: E402

st.set_page_config(page_title="Bank Screener", layout="wide")

st.title("Bank Screener")

countries = get_available_countries()

selected_countries = st.multiselect(
    "Country filter",
    options=countries,
    default=countries,
)

min_score, max_score = st.slider(
    "Vulnerability score range",
    min_value=0.0,
    max_value=100.0,
    value=(0.0, 100.0),
    step=1.0,
)

if selected_countries:
    country_filter = ", ".join(f"'{country}'" for country in selected_countries)
else:
    country_filter = "''"

data = run_query(f"""
    SELECT
        v.vulnerability_rank,
        v.bank_id,
        COALESCE(NULLIF(l.entity_name, ''), v.bank_id) AS bank_name,
        v.country_code,
        v.vulnerability_score,
        v.cet1_ratio_transitional,
        v.leverage_ratio_transitional,
        v.total_capital_ratio_transitional,
        v.total_risk_exposure_amount,
        v.rwa_density,
        v.npl_proxy_ratio,
        v.sovereign_hhi,
        v.top_sovereign_share,
        v.macro_country_risk_score
    FROM vulnerability_scores v
    LEFT JOIN lei_reference l
        ON v.lei_code = l.lei_code
    WHERE v.country_code IN ({country_filter})
      AND v.vulnerability_score BETWEEN {min_score} AND {max_score}
    ORDER BY v.vulnerability_rank
    """)

st.subheader("Filtered banks")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True,
)

if not data.empty:
    st.subheader("Bank risk scatter")
    st.plotly_chart(scatter_vulnerability_vs_cet1(data), use_container_width=True)

    selected_bank_name = st.selectbox(
        "Select a bank for details",
        options=data["bank_name"].tolist(),
    )

    selected_bank = data.loc[data["bank_name"] == selected_bank_name, "bank_id"].iloc[0]

    bank_detail = run_query(f"""
        SELECT *
        FROM vulnerability_scores
        WHERE bank_id = '{selected_bank}'
        """)

    scenario_detail = run_query(f"""
        SELECT
            scenario_id,
            baseline_npl_proxy_ratio,
            projected_npl_proxy_ratio,
            npl_proxy_increase,
            capital_impact,
            cet1_ratio_transitional,
            post_stress_cet1_ratio,
            breaches_cet1_threshold,
            breaches_management_buffer
        FROM capital_impact_results
        WHERE bank_id = '{selected_bank}'
        ORDER BY scenario_id
        """)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Vulnerability components")
        st.dataframe(bank_detail, use_container_width=True, hide_index=True)

    with col2:
        st.markdown("### Scenario results")
        st.dataframe(scenario_detail, use_container_width=True, hide_index=True)
else:
    st.info("No banks match the selected filters.")
