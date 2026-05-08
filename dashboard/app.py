"""
MASA 2026 Hackathon – Climate Risk Intelligence Dashboard
=========================================================
Entry point — defines page config, shared sidebar filters (stored in
session_state so every page can read them), and the navigation manifest.
"""

import streamlit as st

from utils.config import (
    SEA_COUNTRIES,
    PATH_WDI, PATH_EMDAT, PATH_PREDS, PATH_MODEL_GHG, PATH_MODEL_PM25,
)
from utils.ui_helpers import inject_css

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="MASA 2026 · Climate Risk Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()

# ── Shared sidebar — rendered on every page ───────────────────────────────────
with st.sidebar:
    st.markdown("**Filters**")

    # Keys store values in session_state so every page can read them
    st.multiselect(
        "Countries", SEA_COUNTRIES, default=SEA_COUNTRIES[:5],
        key="selected_countries",
    )
    st.slider("Year Range", 1990, 2024, (2000, 2024), key="year_range")

    st.markdown("---")
    st.caption("Data: World Bank WDI · EM-DAT · Model: XGBoost")

# ── Navigation manifest ───────────────────────────────────────────────────────
pg = st.navigation(
    [
        st.Page("pages/overview.py",           title="Executive Overview",  icon=":material/dashboard:"),
        st.Page("pages/sectoral_emissions.py", title="Sectoral Emissions",  icon=":material/factory:"),
        st.Page("pages/air_quality.py",        title="Air Quality & Health",icon=":material/air:"),
        st.Page("pages/energy_transition.py",  title="Energy Transition",   icon=":material/bolt:"),
        st.Page("pages/geographic_risk.py",    title="Geographic Risk",     icon=":material/map:"),
        st.Page("pages/predictive_model.py",   title="Predictive Model",    icon=":material/model_training:"),
        st.Page("pages/scenario_simulator.py", title="Scenario Simulator",  icon=":material/science:"),
    ],
)

pg.run()
