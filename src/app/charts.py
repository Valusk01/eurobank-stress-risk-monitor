"""
Reusable Plotly chart functions for the Streamlit dashboard.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def vulnerability_bar_chart(dataframe: pd.DataFrame) -> go.Figure:
    """
    Bar chart of top vulnerability scores.
    """
    figure = px.bar(
        dataframe,
        x="vulnerability_score",
        y=(
            "bank_name_display"
            if "bank_name_display" in dataframe.columns
            else "bank_id"
        ),
        color="country_code",
        orientation="h",
        hover_data=[
            "cet1_ratio_transitional",
            "leverage_ratio_transitional",
            "rwa_density",
            "npl_proxy_ratio",
            "sovereign_hhi",
            "macro_country_risk_score",
        ],
        title="Top banks by vulnerability score",
    )

    figure.update_layout(
        yaxis={"categoryorder": "total ascending"},
        xaxis_title="Vulnerability score",
        yaxis_title="Bank",
        height=600,
    )

    return figure


def scenario_capital_chart(dataframe: pd.DataFrame) -> go.Figure:
    """
    Bar chart of average post-stress CET1 by scenario.
    """
    figure = px.bar(
        dataframe,
        x="scenario_id",
        y="avg_post_stress_cet1",
        color="scenario_id",
        title="Average post-stress CET1 ratio by scenario",
        hover_data=[
            "avg_starting_cet1",
            "avg_capital_impact",
            "cet1_breaches",
            "management_buffer_breaches",
        ],
    )

    figure.update_layout(
        xaxis_title="Scenario",
        yaxis_title="Average post-stress CET1 ratio",
        showlegend=False,
    )

    return figure


def macro_risk_chart(dataframe: pd.DataFrame) -> go.Figure:
    """
    Country macro-risk bar chart.
    """
    figure = px.bar(
        dataframe,
        x="country_code",
        y="macro_country_risk_score",
        color="macro_country_risk_score",
        hover_data=[
            "real_gdp_growth",
            "unemployment_rate",
            "inflation_rate",
            "house_price_growth",
            "government_debt_to_gdp",
        ],
        title="Country macro-risk score",
    )

    figure.update_layout(
        xaxis_title="Country",
        yaxis_title="Macro-risk score",
        coloraxis_showscale=False,
    )

    return figure


def scatter_vulnerability_vs_cet1(dataframe: pd.DataFrame) -> go.Figure:
    """
    Scatter plot of vulnerability score versus CET1 ratio.
    """
    figure = px.scatter(
        dataframe,
        x="cet1_ratio_transitional",
        y="vulnerability_score",
        color="country_code",
        size="total_risk_exposure_amount",
        hover_name="bank_id",
        hover_data=[
            "leverage_ratio_transitional",
            "rwa_density",
            "npl_proxy_ratio",
            "sovereign_hhi",
        ],
        title="Vulnerability score versus CET1 ratio",
    )

    figure.update_layout(
        xaxis_title="CET1 ratio",
        yaxis_title="Vulnerability score",
    )

    return figure


def network_metric_bar_chart(dataframe: pd.DataFrame, metric: str) -> go.Figure:
    """
    Bar chart for top network nodes by selected metric.
    """
    figure = px.bar(
        dataframe,
        x=metric,
        y="node_label" if "node_label" in dataframe.columns else "node_id",
        color="country_code",
        orientation="h",
        hover_data=["node_type", "degree", "weighted_degree", "pagerank"],
        title=f"Top network nodes by {metric}",
    )

    figure.update_layout(
        yaxis={"categoryorder": "total ascending"},
        xaxis_title=metric,
        yaxis_title="Node",
        height=600,
    )

    return figure
