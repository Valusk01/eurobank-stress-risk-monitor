from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.charts import network_metric_bar_chart  # noqa: E402
from src.app.data_access import run_query  # noqa: E402

st.set_page_config(page_title="Systemic-Risk Network", layout="wide")

st.title("Systemic-Risk Network")

st.warning(
    "This page shows bank-sovereign and common-exposure networks. "
    "It does not represent direct interbank exposures or direct contagion."
)

summary = run_query("""
    SELECT
        network_type,
        MAX(number_of_nodes) AS number_of_nodes,
        MAX(number_of_edges) AS number_of_edges,
        ROUND(MAX(density), 6) AS density
    FROM network_metrics
    GROUP BY network_type
    ORDER BY network_type
    """)

st.subheader("Network summary")
st.dataframe(summary, use_container_width=True, hide_index=True)

network_type = st.selectbox(
    "Network type",
    options=["common_exposure", "bank_sovereign"],
)

node_type_options = (
    ["bank", "sovereign"] if network_type == "bank_sovereign" else ["bank"]
)

node_type = st.selectbox("Node type", options=node_type_options)

metric = st.selectbox(
    "Ranking metric",
    options=[
        "pagerank",
        "weighted_degree",
        "degree_centrality",
        "eigenvector_centrality",
        "betweenness_centrality",
    ],
)

top_n = st.slider("Number of nodes", min_value=10, max_value=50, value=20, step=5)

metrics = run_query(f"""
    SELECT
        m.node_id,
        CASE
            WHEN m.node_type = 'bank'
            THEN COALESCE(NULLIF(l.entity_name, ''), m.node_id)
            ELSE m.node_id
        END AS node_label,
        m.node_type,
        m.country_code,
        m.degree,
        m.weighted_degree,
        m.degree_centrality,
        m.eigenvector_centrality,
        m.pagerank,
        m.betweenness_centrality
    FROM network_metrics m
    LEFT JOIN lei_reference l
        ON REPLACE(m.node_id, 'BANK_', '') = l.lei_code
    WHERE m.network_type = '{network_type}'
      AND m.node_type = '{node_type}'
    ORDER BY {metric} DESC
    LIMIT {top_n}
    """)

st.subheader("Top network nodes")

st.dataframe(metrics, use_container_width=True, hide_index=True)

if not metrics.empty:
    st.plotly_chart(network_metric_bar_chart(metrics, metric), use_container_width=True)

st.subheader("Strongest common-exposure edges")

edges = run_query("""
    SELECT
        e.bank_id_left,
        COALESCE(NULLIF(l1.entity_name, ''), e.bank_id_left) AS bank_name_left,
        e.bank_country_left,
        e.bank_id_right,
        COALESCE(NULLIF(l2.entity_name, ''), e.bank_id_right) AS bank_name_right,
        e.bank_country_right,
        ROUND(e.common_exposure_similarity, 4) AS similarity
    FROM common_exposure_edges e
    LEFT JOIN lei_reference l1
        ON e.bank_id_left = l1.lei_code
    LEFT JOIN lei_reference l2
        ON e.bank_id_right = l2.lei_code
    ORDER BY e.common_exposure_similarity DESC
    LIMIT 50
    """)

st.dataframe(edges, use_container_width=True, hide_index=True)

st.subheader("Network visualisations")

st.markdown("""
    HTML network visualisations are generated in:

    ```text
    outputs/figures/bank_sovereign_network.html
    outputs/figures/common_exposure_network.html
    ```

    Open these files in a browser for the full interactive network layout.
    """)
