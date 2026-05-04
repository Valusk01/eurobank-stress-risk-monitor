"""
Main Streamlit app for the EuroBank Stress & Systemic Risk Monitor.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import get_settings  # noqa: E402

settings = get_settings()

st.set_page_config(
    page_title=settings.app_title,
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🏦 EuroBank Stress & Systemic Risk Monitor")

st.markdown("""
    A public-data macroprudential stress-testing and systemic-risk monitoring
    platform for European banks.

    The project combines EBA Transparency Exercise data, ECB financial-condition
    data, and Eurostat macroeconomic indicators to produce:

    - bank vulnerability indicators;
    - stress scenario simulations;
    - capital-impact estimates;
    - bank-sovereign and common-exposure network analysis.
    """)

st.info(
    "This dashboard uses only free public data. Results are analytical estimates, "
    "not official ECB, EBA, or supervisory outputs."
)

st.subheader("Dashboard Sections")

st.markdown("""
    Use the sidebar to navigate:

    1. **Executive Overview** — headline portfolio metrics and top vulnerable banks.
    2. **Bank Screener** — filter and inspect bank-level indicators.
    3. **Stress Scenarios** — analyse adverse and severe adverse stress results.
    4. **Systemic-Risk Network** — inspect common-exposure and
       bank-sovereign network metrics.
    5. **Country Macro** — compare country-level macro-risk indicators.
    6. **Methodology** — review data, modelling assumptions, and caveats.
    """)

st.subheader("Required Pipeline")

st.code(
    """
python -m src.data.build_all_processed
streamlit run app/streamlit_app.py
""",
    language="bash",
)
