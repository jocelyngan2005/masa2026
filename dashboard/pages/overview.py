"""Page — Executive Overview (standalone Streamlit page)."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from utils.config import SEA_COUNTRIES
from utils.data_loaders import (
    load_ghg_data, load_pm25_data, load_energy_data, load_geodemo_data,
)
from utils.ui_helpers import PLOTLY_THEME, inject_css, kpi, section, insight

inject_css()

# ── Read shared filters from session_state ────────────────────────────────────
selected_countries = st.session_state.get("selected_countries") or SEA_COUNTRIES[:5]
year_range         = st.session_state.get("year_range")         or (2000, 2024)

# ── Load data ─────────────────────────────────────────────────────────────────
df_ghg    = load_ghg_data()
df_pm25   = load_pm25_data()
df_energy = load_energy_data()
df_geo    = load_geodemo_data()

# ── Render ────────────────────────────────────────────────────────────────────
st.title("Climate Risk Intelligence Dashboard")
st.caption("Reinsurance decision support — Southeast Asia focus · Powered by XGBoost")

yr_lo, yr_hi = year_range

# KPI row
section("Key Risk Indicators (2024 Forecast)", icon="dashboard")
c1, c2, c3, c4 = st.columns(4)

ghg_latest  = df_ghg[df_ghg["year"] == 2023]["value"].sum()
ghg_prev    = df_ghg[df_ghg["year"] == 2022]["value"].sum()
ghg_delta   = (ghg_latest - ghg_prev) / ghg_prev * 100

pm25_latest = df_pm25[df_pm25["year"] == 2023]["pm25"].mean()
pm25_prev   = df_pm25[df_pm25["year"] == 2022]["pm25"].mean()
pm25_delta  = (pm25_latest - pm25_prev) / pm25_prev * 100

coal_latest = df_energy[(df_energy["year"] == 2023) & (df_energy["source"] == "Coal")]["share"].mean()
coal_prev   = df_energy[(df_energy["year"] == 2022) & (df_energy["source"] == "Coal")]["share"].mean()
coal_delta  = (coal_latest - coal_prev) / coal_prev * 100

ren_latest  = df_energy[(df_energy["year"] == 2023) & (df_energy["source"] == "Renewables (excl. Hydro)")]["share"].mean()
ren_prev    = df_energy[(df_energy["year"] == 2022) & (df_energy["source"] == "Renewables (excl. Hydro)")]["share"].mean()
ren_delta   = (ren_latest - ren_prev) / ren_prev * 100

c1.markdown(kpi("Total GHG Emissions", f"{ghg_latest/1000:.1f} Gt CO₂e", ghg_delta,  card_class="warn"),   unsafe_allow_html=True)
c2.markdown(kpi("Avg PM2.5 Exposure",  f"{pm25_latest:.1f} µg/m³",       pm25_delta, card_class="warn"),   unsafe_allow_html=True)
c3.markdown(kpi("Coal Energy Share",   f"{coal_latest:.1f}%",            coal_delta, card_class="danger"), unsafe_allow_html=True)
c4.markdown(kpi("Renewables Share",    f"{ren_latest:.1f}%",             ren_delta,  card_class="good"),   unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Multi-metric trend + country heatmap side by side
col_l, col_r = st.columns([3, 2])

with col_l:
    section("Multi-Indicator Risk Trend (SEA Region)", icon="timeline")
    ghg_yr  = (df_ghg[(df_ghg["year"] >= yr_lo) & (df_ghg["year"] <= yr_hi)]
               .groupby("year")["value"].sum().reset_index())
    pm25_yr = (df_pm25[(df_pm25["year"] >= yr_lo) & (df_pm25["year"] <= yr_hi)]
               .groupby("year")["pm25"].mean().reset_index())

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Scatter(
        x=ghg_yr["year"], y=ghg_yr["value"], name="Total GHG (Mt CO₂e)",
        line=dict(color="#F59E0B", width=2.5),
        fill="tozeroy", fillcolor="rgba(245,158,11,0.07)",
    ), secondary_y=False)
    fig.add_trace(go.Scatter(
        x=pm25_yr["year"], y=pm25_yr["pm25"], name="Avg PM2.5 (µg/m³)",
        line=dict(color="#3B82F6", width=2.5, dash="dot"),
    ), secondary_y=True)
    fig.update_layout(**PLOTLY_THEME, height=320,
                      legend=dict(orientation="h", y=-0.25),
                      margin=dict(t=20, b=10, l=10, r=10))
    fig.update_yaxes(title_text="GHG (Mt CO₂e)", secondary_y=False, gridcolor="#E2E8F0")
    fig.update_yaxes(title_text="PM2.5 (µg/m³)", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

with col_r:
    section("Country Risk Heatmap", icon="grid_on")
    risk_pivot = (
        df_pm25[
            (df_pm25["year"] >= yr_lo) & (df_pm25["year"] <= yr_hi) &
            (df_pm25["country"].isin(selected_countries))
        ]
        .groupby(["country", "year"])["pm25"].mean()
        .unstack("year").iloc[:, -10:]
    )
    fig_heat = px.imshow(
        risk_pivot,
        color_continuous_scale=["#EFF6FF", "#93C5FD", "#F59E0B", "#EF4444"],
        aspect="auto", labels=dict(color="PM2.5"),
    )
    fig_heat.update_layout(**PLOTLY_THEME, height=320, margin=dict(t=20, b=10, l=10, r=10))
    st.plotly_chart(fig_heat, use_container_width=True)

insight(
    "GHG emissions have risen steadily driven by Power Industry and Industrial Processes, "
    "while PM2.5 shows a structural decline with acute shock spikes (e.g., 2015 El Niño haze). "
    "Countries maintaining high coal dependency face compounding tail risks."
)

# Country risk scorecard
st.markdown("<br>", unsafe_allow_html=True)
section("Country Risk Scorecard", icon="leaderboard")
scorecard = df_geo[df_geo["country"].isin(selected_countries)].copy()
scorecard = scorecard.rename(columns={
    "pop_density": "Pop Density (ppl/km²)",
    "urban_pct":   "Urban Pop (%)",
    "risk_score":  "Composite Risk Score",
})
scorecard["Risk Level"] = scorecard["Composite Risk Score"].apply(
    lambda x: "High" if x >= 70 else ("Medium" if x >= 50 else "Low")
)
st.dataframe(
    scorecard[["country", "Pop Density (ppl/km²)", "Urban Pop (%)",
               "Composite Risk Score", "Risk Level"]],
    use_container_width=True, hide_index=True,
)
