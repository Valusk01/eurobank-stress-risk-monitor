from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app.charts import macro_risk_chart  # noqa: E402
from src.app.data_access import run_query  # noqa: E402

st.set_page_config(page_title="Country Macro", layout="wide")

st.title("Country Macro Risk")

macro = run_query("""
    SELECT *
    FROM macro_indicators
    ORDER BY country_code
    """)

st.subheader("Macro-risk indicators")

st.dataframe(macro, use_container_width=True, hide_index=True)

if not macro.empty:
    st.plotly_chart(macro_risk_chart(macro), use_container_width=True)

    selected_indicator = st.selectbox(
        "Indicator",
        options=[
            "real_gdp_growth",
            "unemployment_rate",
            "inflation_rate",
            "house_price_growth",
            "government_debt_to_gdp",
            "macro_country_risk_score",
        ],
    )

    figure = px.bar(
        macro,
        x="country_code",
        y=selected_indicator,
        color=selected_indicator,
        title=f"{selected_indicator} by country",
    )
    figure.update_layout(coloraxis_showscale=False)
    st.plotly_chart(figure, use_container_width=True)

st.caption(
    "Macro indicators are derived from Eurostat public data. Some values may be "
    "imputed using documented fallback rules when country data are incomplete."
)
