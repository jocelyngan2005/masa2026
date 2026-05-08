"""Page — Sectoral GHG Emissions (standalone Streamlit page)."""

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.config import SEA_COUNTRIES, SECTORS
from utils.data_loaders import load_ghg_data
from utils.ui_helpers import PLOTLY_THEME, inject_css, insight

inject_css()

# ── Read shared filters ───────────────────────────────────────────────────────
selected_countries = st.session_state.get("selected_countries") or SEA_COUNTRIES[:5]
year_range         = st.session_state.get("year_range")         or (2000, 2024)

# ── Load data ─────────────────────────────────────────────────────────────────
df_ghg = load_ghg_data()

# ── Render ────────────────────────────────────────────────────────────────────
st.title("Sectoral GHG Emissions Analysis")
st.caption("Identify which industrial sectors drive portfolio-level transition and physical risk.")

yr_lo, yr_hi = year_range
df_s = df_ghg[
    df_ghg["country"].isin(selected_countries) &
    (df_ghg["year"] >= yr_lo) & (df_ghg["year"] <= yr_hi)
]

tab1, tab2, tab3 = st.tabs(["Sector Heatmap", "Time Series", "Composition"])

with tab1:
    agg = df_s.groupby(["sector", "year"])["value"].mean().unstack("year")
    fig = px.imshow(
        agg,
        color_continuous_scale=["#EFF6FF", "#93C5FD", "#F59E0B", "#EF4444"],
        aspect="auto", labels=dict(color="Mt CO₂e"), text_auto=".0f",
    )
    fig.update_layout(**PLOTLY_THEME, height=350, margin=dict(t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)
    insight(
        "Power Industry and Industrial Processes dominate emissions growth. "
        "For a reinsurer, these sectors flag 'Carbon Tax Liability' and 'Business Interruption' "
        "exposure in industrial client portfolios."
    )

with tab2:
    sector_sel = st.multiselect("Sectors", SECTORS, default=SECTORS, key="sec_sel")
    df_line = (
        df_s[df_s["sector"].isin(sector_sel)]
        .groupby(["year", "sector"])["value"].mean()
        .reset_index()
    )
    fig = px.line(
        df_line, x="year", y="value", color="sector",
        color_discrete_sequence=px.colors.qualitative.Set2,
        markers=True,
        labels={"value": "Avg Emissions (Mt CO₂e)", "year": "Year"},
    )
    fig.update_layout(**PLOTLY_THEME, height=400, legend=dict(orientation="h", y=-0.25))
    fig.update_yaxes(gridcolor="#E2E8F0")
    fig.update_xaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    yr_pick = st.slider("Select Year", yr_lo, yr_hi, min(2022, yr_hi), key="pie_yr")
    df_pie = (
        df_s[df_s["year"] == yr_pick]
        .groupby(["country", "sector"])["value"].mean()
        .reset_index()
    )
    fig = px.bar(
        df_pie, x="country", y="value", color="sector",
        barmode="stack",
        color_discrete_sequence=px.colors.qualitative.Set2,
        labels={"value": "Mt CO₂e", "country": "Country"},
    )
    fig.update_layout(**PLOTLY_THEME, height=420, legend=dict(orientation="h", y=-0.3))
    fig.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)
