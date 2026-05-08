"""Page — Energy Transition Tracker (standalone Streamlit page)."""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.config import SEA_COUNTRIES
from utils.data_loaders import load_energy_data
from utils.ui_helpers import PLOTLY_THEME, inject_css, insight

inject_css()

# ── Read shared filters ───────────────────────────────────────────────────────
selected_countries = st.session_state.get("selected_countries") or SEA_COUNTRIES[:5]
year_range         = st.session_state.get("year_range")         or (2000, 2024)

# ── Load data ─────────────────────────────────────────────────────────────────
df_energy = load_energy_data()

# ── Render ────────────────────────────────────────────────────────────────────
st.title("Energy Transition Tracker")
st.caption("Track the coal-to-renewables shift — a key driver of long-term PM2.5 and carbon risk.")

yr_lo, yr_hi = year_range

tab1, tab2, tab3 = st.tabs(["Mix Over Time", "Coal vs Renewables", "2030 Stress Test"])

with tab1:
    country_e = st.selectbox("Country", selected_countries, key="energy_country")
    df_e = df_energy[
        (df_energy["country"] == country_e) &
        (df_energy["year"] >= yr_lo) & (df_energy["year"] <= yr_hi)
    ]
    fig = px.area(
        df_e, x="year", y="share", color="source",
        groupnorm="fraction",
        color_discrete_map={
            "Coal": "#EF4444", "Natural Gas": "#F59E0B",
            "Oil": "#FB923C", "Hydroelectric": "#10B981",
            "Renewables (excl. Hydro)": "#22C55E",
        },
        labels={"share": "Share (%)", "year": "Year"},
    )
    fig.update_layout(**PLOTLY_THEME, height=420, legend=dict(orientation="h", y=-0.2))
    fig.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)
    insight(
        "The persistence of Coal (red band) represents a long-term carbon liability. "
        "Countries maintaining high coal share face elevated physical risk, regulatory risk, "
        "and potential 'stranded asset' exposure in their energy infrastructure portfolios."
    )

with tab2:
    df_cr = (
        df_energy[
            df_energy["source"].isin(["Coal", "Renewables (excl. Hydro)"]) &
            df_energy["country"].isin(selected_countries) &
            (df_energy["year"] >= yr_lo) & (df_energy["year"] <= yr_hi)
        ]
        .groupby(["year", "source"])["share"].mean()
        .reset_index()
    )
    fig = px.line(
        df_cr, x="year", y="share", color="source",
        color_discrete_map={"Coal": "#EF4444", "Renewables (excl. Hydro)": "#22C55E"},
        markers=True,
        labels={"share": "Avg Share (%)", "year": "Year"},
    )
    coal_s = df_cr[df_cr["source"] == "Coal"].set_index("year")["share"]
    ren_s  = df_cr[df_cr["source"] == "Renewables (excl. Hydro)"].set_index("year")["share"]
    common = coal_s.index.intersection(ren_s.index)
    diff   = ren_s[common] - coal_s[common]
    sign_changes = diff[(diff.shift(1) < 0) & (diff >= 0)]
    cross_yr = int(sign_changes.index[0]) if len(sign_changes) > 0 else None
    if cross_yr:
        fig.add_vline(x=cross_yr, line_dash="dash", line_color="#3B82F6",
                      annotation_text=f"Crossover: {cross_yr}",
                      annotation_font_color="#3B82F6")
    fig.update_layout(**PLOTLY_THEME, height=400, legend=dict(orientation="h", y=-0.2))
    fig.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)
    if cross_yr:
        insight(
            f"The renewable crossover is estimated at <strong>{cross_yr}</strong> for the selected countries. "
            "Post-crossover, physical climate risks from fossil fuel combustion begin to structurally decline."
        )

with tab3:
    st.markdown("Adjust the 2030 energy mix scenario and observe impact on modelled PM2.5 risk.")
    c1, c2 = st.columns(2)
    with c1:
        coal_2030  = st.slider("Coal Share in 2030 (%)", 0, 80, 35, key="coal30")
        gas_2030   = st.slider("Natural Gas Share (%)",  0, 60, 25, key="gas30")
    with c2:
        ren_2030   = st.slider("Renewables Share (%)",   0, 80, 30, key="ren30")
        hydro_2030 = st.slider("Hydro Share (%)",        0, 40, 10, key="hydro30")

    total_share    = coal_2030 + gas_2030 + ren_2030 + hydro_2030
    oil_2030       = max(0, 100 - total_share)
    pm25_estimated = 5 + coal_2030 * 0.22 + gas_2030 * 0.05 - ren_2030 * 0.12 + oil_2030 * 0.08
    risk_level     = "High" if pm25_estimated > 20 else ("Moderate" if pm25_estimated > 10 else "Low")

    st.markdown("<br>", unsafe_allow_html=True)
    res1, res2, res3 = st.columns(3)
    res1.metric("Estimated Avg PM2.5 (2030)", f"{pm25_estimated:.1f} µg/m³",
                f"{pm25_estimated - 15:.1f} vs 2023 baseline")
    res2.metric("Energy Mix Total", f"{total_share + oil_2030}%", "Oil auto-filled")
    res3.metric("Risk Classification", risk_level)

    labels = ["Coal", "Natural Gas", "Oil", "Hydro", "Renewables"]
    values = [coal_2030, gas_2030, oil_2030, hydro_2030, ren_2030]
    colors = ["#EF4444", "#F59E0B", "#FB923C", "#10B981", "#22C55E"]
    fig_pie = go.Figure(go.Pie(
        labels=labels, values=values,
        marker=dict(colors=colors),
        hole=0.45, textinfo="label+percent",
    ))
    fig_pie.update_layout(**PLOTLY_THEME, height=360, margin=dict(t=20, b=10))
    st.plotly_chart(fig_pie, use_container_width=True)
