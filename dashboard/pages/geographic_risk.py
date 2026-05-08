"""Page — Geographic Risk Intelligence (standalone Streamlit page)."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.config import SEA_COUNTRIES
from utils.data_loaders import load_geodemo_data, load_pm25_data, load_ghg_data
from utils.ui_helpers import PLOTLY_THEME, inject_css, insight

inject_css()

# ── Read shared filters ───────────────────────────────────────────────────────
selected_countries = st.session_state.get("selected_countries") or SEA_COUNTRIES[:5]
year_range         = st.session_state.get("year_range")         or (2000, 2024)

# ── Load data ─────────────────────────────────────────────────────────────────
df_geo  = load_geodemo_data()
df_pm25 = load_pm25_data()
df_ghg  = load_ghg_data()

# ── Render ────────────────────────────────────────────────────────────────────
st.title("Geographic Risk Intelligence")
st.caption("Identify high-value, high-exposure hubs where concentrated risk creates non-linear losses.")

yr_lo, yr_hi = year_range

tab1, tab2 = st.tabs(["Risk Concentration", "Risk Rankings"])

with tab1:
    yr_geo = st.slider("Year for GHG overlay", yr_lo, yr_hi, min(2022, yr_hi), key="geo_yr")
    ghg_by_country = (
        df_ghg[(df_ghg["year"] == yr_geo) & (df_ghg["country"].isin(selected_countries))]
        .groupby("country")["value"].sum()
        .reset_index()
        .rename(columns={"value": "total_ghg"})
    )
    df_bubble = (
        df_geo[df_geo["country"].isin(selected_countries)]
        .merge(ghg_by_country, on="country", how="left")
    )
    fig = px.scatter(
        df_bubble,
        x="pop_density", y="urban_pct",
        size="population", color="risk_score",
        hover_name="country",
        hover_data={"pop_density": ":.0f", "urban_pct": ":.1f",
                    "risk_score": ":.0f", "total_ghg": ":.1f"},
        size_max=60,
        color_continuous_scale=["#10B981", "#3B82F6", "#F59E0B", "#EF4444"],
        labels={
            "pop_density": "Population Density (ppl/km²)",
            "urban_pct":   "Urban Population (%)",
            "risk_score":  "Risk Score",
        },
    )
    fig.add_annotation(x=8358, y=100, text="Singapore<br>Ultra-High Density",
                       showarrow=True, arrowhead=2,
                       font=dict(color="#F59E0B"), arrowcolor="#F59E0B")
    fig.update_layout(**PLOTLY_THEME, height=480, margin=dict(t=20, b=10))
    fig.update_xaxes(gridcolor="#E2E8F0")
    fig.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)
    insight(
        "Countries in the top-right quadrant (high density + high urbanisation) like Singapore "
        "represent maximum concentration of insured value per km². A single regional PM2.5 shock "
        "or catastrophic event in these hubs generates non-linear claim cascades."
    )

with tab2:
    df_rank = df_geo[df_geo["country"].isin(selected_countries)].copy()
    df_rank["pm25_2023"] = df_rank["country"].map(
        df_pm25[df_pm25["year"] == 2023].set_index("country")["pm25"]
    )
    df_rank = df_rank.sort_values("risk_score", ascending=False)

    radar_countries = st.multiselect(
        "Compare Countries (Radar)", selected_countries,
        default=selected_countries[:3], key="radar_sel",
    )
    categories = ["Risk Score", "Pop Density\n(norm)", "Urban %", "PM2.5\n(norm)"]
    fig_radar  = go.Figure()
    colors_r   = ["#F59E0B", "#3B82F6", "#10B981", "#EF4444", "#8B5CF6"]

    for i, c in enumerate(radar_countries):
        row = df_rank[df_rank["country"] == c]
        if row.empty:
            continue
        row = row.iloc[0]
        vals = [
            row["risk_score"] / 100,
            min(row["pop_density"] / 8358, 1.0),
            row["urban_pct"] / 100,
            min(row.get("pm25_2023", 15) / 35, 1.0),
        ]
        vals_norm = [v * 100 for v in vals]
        fig_radar.add_trace(go.Scatterpolar(
            r=vals_norm + [vals_norm[0]],
            theta=categories + [categories[0]],
            fill="toself", name=c,
            line=dict(color=colors_r[i % len(colors_r)]),
            opacity=0.45,
        ))

    fig_radar.update_layout(
        **PLOTLY_THEME,
        polar=dict(
            radialaxis=dict(range=[0, 100], gridcolor="#E2E8F0", color="#64748B"),
            angularaxis=dict(color="#64748B"),
            bgcolor="#F8FAFC",
        ),
        height=440,
    )
    st.plotly_chart(fig_radar, use_container_width=True)
