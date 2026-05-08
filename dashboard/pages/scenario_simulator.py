"""Page — Climate Risk Scenario Simulator (standalone Streamlit page)."""

import plotly.graph_objects as go
import streamlit as st

from utils.ui_helpers import PLOTLY_THEME, inject_css, section, insight

inject_css()

# ── Render ────────────────────────────────────────────────────────────────────
st.title("Climate Risk Scenario Simulator")
st.caption("Stress-test your portfolio assumptions. Adjust macro drivers and see projected 2030 outcomes.")

section("Configure 2030 Scenario Parameters", icon="tune")
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("**Economic Drivers**")
    gdp_growth   = st.slider("GDP/Capita Annual Growth (%)",    -2.0, 8.0,  3.5, 0.1)
    carbon_int   = st.slider("Carbon Intensity Change (%/yr)",  -5.0, 2.0, -1.5, 0.1)
    pop_growth   = st.slider("Population Growth (%/yr)",         0.0, 3.5,  1.2, 0.1)
with c2:
    st.markdown("**Energy Policy**")
    coal_phase   = st.slider("Coal Phase-Out Rate (%/yr)",       0.0, 6.0,  2.5, 0.1)
    ren_ramp     = st.slider("Renewables Ramp-Up (%/yr)",        0.0, 8.0,  4.0, 0.1)
    carbon_tax   = st.slider("Carbon Tax Introduced (USD/t CO₂)", 0, 150,     0,   10)
with c3:
    st.markdown("**Health & Adaptation**")
    health_inv   = st.slider("Health Spend Growth (%/yr)",        0.0, 10.0,  5.0, 0.1)
    adapt_invest = st.slider("Climate Adaptation Invest (USD bn)",   0,   50,   10,   5)
    forest_rest  = st.slider("Forest Restoration Area (M ha)",       0,   20,    5,   1)

horizon   = 2030 - 2023
ghg_base  = 1200.0
pm25_base = 18.5
hs_base   = 350.0

ghg_2030 = ghg_base * (
    (1 + gdp_growth / 100) ** horizon *
    (1 + carbon_int / 100) ** horizon *
    (1 + pop_growth / 100) ** horizon *
    (1 - coal_phase / 100 * 0.4) ** horizon *
    (1 - ren_ramp   / 100 * 0.15) ** horizon *
    max(0.6, 1 - carbon_tax * 0.002)
)
pm25_2030 = pm25_base * (
    (1 - coal_phase / 100 * 0.5) ** horizon *
    (1 - ren_ramp   / 100 * 0.1) ** horizon *
    (1 - forest_rest * 0.005)
)
hs_2030 = hs_base * (1 + health_inv / 100) ** horizon

ghg_delta  = (ghg_2030  - ghg_base)  / ghg_base  * 100
pm25_delta = (pm25_2030 - pm25_base) / pm25_base * 100

risk_idx   = (
    min(ghg_2030 / 2000, 1.0)   * 40 +
    min(pm25_2030 / 35,  1.0)   * 30 +
    max(0, 1 - ren_ramp  / 8)   * 15 +
    max(0, 1 - adapt_invest / 50) * 15
)
risk_label = "HIGH" if risk_idx > 65 else ("MODERATE" if risk_idx > 40 else "LOW")

st.markdown("---")
section("2030 Scenario Outcomes", icon="assessment")
o1, o2, o3, o4 = st.columns(4)
o1.metric("GHG Emissions 2030",   f"{ghg_2030:.0f} Mt",     f"{ghg_delta:+.1f}% vs 2023")
o2.metric("Avg PM2.5 2030",       f"{pm25_2030:.1f} µg/m³", f"{pm25_delta:+.1f}%")
o3.metric("Health Spend 2030",    f"${hs_2030:.0f}/cap",    f"+{health_inv:.1f}%/yr")
o4.metric("Composite Risk Index", f"{risk_idx:.1f}/100",    risk_label)

st.markdown("<br>", unsafe_allow_html=True)
col_g, col_p = st.columns(2)
years_proj = list(range(2023, 2031))

with col_g:
    section("GHG Trajectory (Baseline vs Scenario)", icon="show_chart")
    ghg_path = [ghg_base * (
        (1 + gdp_growth / 100) ** t *
        (1 + carbon_int / 100) ** t *
        (1 + pop_growth / 100) ** t *
        (1 - coal_phase / 100 * 0.4) ** t *
        (1 - ren_ramp   / 100 * 0.15) ** t *
        max(0.6, 1 - carbon_tax * 0.002)
    ) for t in range(len(years_proj))]
    ghg_base_path = [ghg_base * (1 + 0.025) ** t for t in range(len(years_proj))]

    fig_proj = go.Figure()
    fig_proj.add_trace(go.Scatter(x=years_proj, y=ghg_base_path, name="BAU Baseline",
                                  line=dict(color="#94A3B8", dash="dash", width=1.5)))
    fig_proj.add_trace(go.Scatter(x=years_proj, y=ghg_path, name="Your Scenario",
                                  line=dict(color="#F59E0B", width=2.5),
                                  fill="tozeroy", fillcolor="rgba(245,158,11,0.07)"))
    fig_proj.update_layout(**PLOTLY_THEME, height=320, margin=dict(t=20, b=10),
                           legend=dict(orientation="h", y=-0.25))
    fig_proj.update_yaxes(title_text="GHG (Mt CO₂e)", gridcolor="#E2E8F0")
    st.plotly_chart(fig_proj, use_container_width=True)

with col_p:
    section("PM2.5 Trajectory", icon="air")
    pm25_path = [pm25_base * (
        (1 - coal_phase / 100 * 0.5) ** t *
        (1 - ren_ramp   / 100 * 0.1) ** t *
        (1 - forest_rest * 0.005)
    ) for t in range(len(years_proj))]
    pm25_base_path = [pm25_base * (1 - 0.01) ** t for t in range(len(years_proj))]

    fig_pm = go.Figure()
    fig_pm.add_trace(go.Scatter(x=years_proj, y=pm25_base_path, name="BAU Baseline",
                                line=dict(color="#94A3B8", dash="dash", width=1.5)))
    fig_pm.add_trace(go.Scatter(x=years_proj, y=pm25_path, name="Your Scenario",
                                line=dict(color="#3B82F6", width=2.5)))
    fig_pm.add_hline(y=5, line_dash="dot", line_color="#10B981",
                     annotation_text="WHO Guideline", annotation_font_color="#10B981")
    fig_pm.update_layout(**PLOTLY_THEME, height=320, margin=dict(t=20, b=10),
                         legend=dict(orientation="h", y=-0.25))
    fig_pm.update_yaxes(title_text="PM2.5 (µg/m³)", gridcolor="#E2E8F0")
    st.plotly_chart(fig_pm, use_container_width=True)

section("Portfolio Risk Gauge", icon="speed")
fig_gauge = go.Figure(go.Indicator(
    mode="gauge+number+delta",
    value=risk_idx,
    delta={
        "reference": 50,
        "increasing": {"color": "#EF4444"},
        "decreasing": {"color": "#10B981"},
    },
    gauge={
        "axis": {"range": [0, 100], "tickcolor": "#64748B"},
        "bar":  {"color": "#3B82F6"},
        "steps": [
            {"range": [0,  40], "color": "#ECFDF5"},
            {"range": [40, 65], "color": "#FFFBEB"},
            {"range": [65,100], "color": "#FEF2F2"},
        ],
        "threshold": {"line": {"color": "#EF4444", "width": 3}, "value": 65},
    },
    title={"text": f"Composite Climate Risk Index — {risk_label}",
           "font": {"color": "#1E293B"}},
    number={"suffix": "/100", "font": {"color": "#1E293B"}},
))
fig_gauge.update_layout(**PLOTLY_THEME, height=320, margin=dict(t=40, b=10))
st.plotly_chart(fig_gauge, use_container_width=True)

insight(
    f"Under this scenario, GHG emissions are projected to reach <strong>{ghg_2030:.0f} Mt CO₂e</strong> "
    f"({ghg_delta:+.1f}% vs 2023) and PM2.5 exposure to <strong>{pm25_2030:.1f} µg/m³</strong> "
    f"({pm25_delta:+.1f}%) by 2030. "
    f"The composite risk index of <strong>{risk_idx:.1f}/100</strong> signals a <strong>{risk_label}</strong> "
    "portfolio exposure level. Increasing coal phase-out and renewables ramp-up have the "
    "largest marginal risk reduction per unit of policy effort."
)
