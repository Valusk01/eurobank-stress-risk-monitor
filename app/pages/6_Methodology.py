from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


st.set_page_config(page_title="Methodology", layout="wide")

st.title("Methodology and Caveats")

st.markdown("""
    ## Data Sources

    The dashboard uses only free public data:

    - **EBA Transparency Exercise** for bank-level capital, risk, credit,
      and sovereign exposure data.
    - **ECB Data Portal** for monetary-policy and financial-condition indicators.
    - **Eurostat** for macroeconomic indicators.

    No paid datasets such as Bloomberg, Refinitiv, Haver, Capital IQ,
    Orbis, or BankFocus are used.

    ---

    ## Vulnerability Score

    The vulnerability score is a transparent relative score based on:

    - capital weakness;
    - leverage weakness;
    - RWA density;
    - credit-quality proxy;
    - sovereign exposure concentration;
    - macro country risk.

    The score is not an official supervisory rating.

    ---

    ## Econometric Stress Model

    The stress model links the public-data credit-quality proxy to:

    - CET1 ratio;
    - leverage ratio;
    - RWA density;
    - sovereign concentration;
    - macro country risk;
    - ECB deposit facility rate.

    The baseline model is pooled OLS with robust standard errors. A bank fixed-effects
    model is also estimated as a robustness check.

    ---

    ## Scenario Engine

    The scenario engine estimates incremental changes in the NPL proxy under baseline,
    adverse, and severe adverse scenarios.

    The baseline scenario has zero incremental capital impact.

    The adverse scenarios use model-implied changes in the NPL proxy and translate them
    into simplified capital impact estimates.

    ---

    ## Network Analysis

    The systemic-risk network module builds:

    - a bank-sovereign exposure network;
    - a bank-to-bank common-exposure network.

    The common-exposure network links banks with similar sovereign exposure profiles.

    This is **not** a direct interbank contagion model.

    ---

    ## Main Limitations

    - The EBA panel is short.
    - The NPL variable is a public-data proxy.
    - The model does not use confidential supervisory microdata.
    - The scenario engine is simplified.
    - The network analysis captures common exposures, not direct counterparty exposures.
    - Results should be interpreted as analytical estimates, not official
    ECB/EBA outputs.
    """)
