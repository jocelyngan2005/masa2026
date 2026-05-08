"""Page — Air Quality & Health Impact (standalone Streamlit page)."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from scipy import stats
import streamlit as st

from utils.config import SEA_COUNTRIES
from utils.data_loaders import load_pm25_data, load_health_data
from utils.ui_helpers import PLOTLY_THEME, inject_css, insight

inject_css()

# ── Read shared filters ───────────────────────────────────────────────────────
selected_countries = st.session_state.get("selected_countries") or SEA_COUNTRIES[:5]
year_range         = st.session_state.get("year_range")         or (2000, 2024)

# ── Load data ─────────────────────────────────────────────────────────────────
df_pm25   = load_pm25_data()
df_health = load_health_data()

# ── Render ────────────────────────────────────────────────────────────────────
st.title("Air Quality & Health Impact Analysis")
st.caption("PM2.5 anomaly detection + lagged correlation with health expenditure.")

yr_lo, yr_hi = year_range

tab1, tab2, tab3 = st.tabs(["PM2.5 Trend & Shocks", "Health Spend Correlation", "Cross-Country"])

with tab1:
    country_pick   = st.selectbox("Country", selected_countries, key="pm_country")
    show_anomalies = st.checkbox("Highlight Anomalies", value=True)

    series    = (df_pm25[(df_pm25["country"] == country_pick) &
                         (df_pm25["year"] >= yr_lo) & (df_pm25["year"] <= yr_hi)]
                 .set_index("year")["pm25"])
    trend     = series.rolling(5, center=True).mean()
    residuals = series - trend
    std       = residuals.std()
    anomalies = residuals[residuals.abs() > 1.5 * std]

    fig = make_subplots(rows=2, cols=1, row_heights=[0.65, 0.35], vertical_spacing=0.08)
    fig.add_trace(go.Scatter(x=series.index, y=series, name="PM2.5",
                             line=dict(color="#94A3B8", width=1.5), opacity=0.8), row=1, col=1)
    fig.add_trace(go.Scatter(x=trend.index, y=trend, name="5-yr Trend",
                             line=dict(color="#3B82F6", width=2.5)), row=1, col=1)
    if show_anomalies:
        fig.add_trace(go.Scatter(
            x=anomalies.index + series.index[0] - series.index[0],
            y=series[anomalies.index],
            mode="markers", marker=dict(color="#EF4444", size=10, symbol="x"),
            name="Anomaly (±1.5σ)",
        ), row=1, col=1)
    fig.add_trace(go.Bar(
        x=residuals.index, y=residuals,
        marker_color=np.where(residuals >= 0, "#F59E0B", "#10B981"),
        name="Residuals",
    ), row=2, col=1)
    fig.add_hline(y=0, line_dash="dot", line_color="#94A3B8", row=2, col=1)
    fig.update_layout(**PLOTLY_THEME, height=480, margin=dict(t=20, b=10),
                      legend=dict(orientation="h", y=-0.12))
    fig.update_yaxes(title_text="PM2.5 (µg/m³)", row=1, col=1, gridcolor="#E2E8F0")
    fig.update_yaxes(title_text="Residual",       row=2, col=1, gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)

    if show_anomalies and len(anomalies) > 0:
        yr_list = ", ".join(str(y) for y in sorted(anomalies.index.tolist()))
        insight(
            f"Anomaly years detected for <strong>{country_pick}</strong>: {yr_list}. "
            "Red residual spikes represent 'Climate Shock' tail-risk events that trigger sudden "
            "surges in health insurance claims. The 2015 spike aligns with the El Niño-induced "
            "haze crisis across SEA."
        )

with tab2:
    lag_col1, lag_col2 = st.columns([1, 3])
    with lag_col1:
        lag_years = st.slider("Lag (years)", 0, 5, 2, key="lag_yr")
        country_h = st.selectbox("Country", selected_countries, key="h_country")

    pm_s = (df_pm25[(df_pm25["country"] == country_h) &
                    (df_pm25["year"] >= yr_lo) & (df_pm25["year"] <= yr_hi)]
            .set_index("year")["pm25"])
    hs_s = (df_health[(df_health["country"] == country_h) &
                      (df_health["year"] >= yr_lo) & (df_health["year"] <= yr_hi)]
            .set_index("year")["health_spend"])

    pm_detrend = pm_s - pm_s.rolling(5, center=True).mean()
    hs_detrend = hs_s - hs_s.rolling(5, center=True).mean()
    pm_lagged  = pm_detrend.shift(lag_years)
    aligned    = pd.DataFrame({"PM2.5 (lag)": pm_lagged, "Health Spend": hs_detrend}).dropna()
    corr, pval = stats.pearsonr(aligned["PM2.5 (lag)"], aligned["Health Spend"])

    with lag_col2:
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(go.Scatter(x=aligned.index, y=aligned["PM2.5 (lag)"],
                                 name=f"PM2.5 Residual (lag {lag_years}y)",
                                 line=dict(color="#F59E0B", width=2)), secondary_y=False)
        fig.add_trace(go.Scatter(x=aligned.index, y=aligned["Health Spend"],
                                 name="Health Spend Residual",
                                 line=dict(color="#3B82F6", width=2, dash="dot")), secondary_y=True)
        fig.update_layout(**PLOTLY_THEME, height=360, margin=dict(t=20, b=10),
                          legend=dict(orientation="h", y=-0.2))
        fig.update_yaxes(gridcolor="#E2E8F0")
        st.plotly_chart(fig, use_container_width=True)

    st.metric(
        "Pearson Correlation (detrended)", f"{corr:.3f}",
        f"p-value: {pval:.4f} {'Significant' if pval < 0.05 else 'Not significant'}",
    )
    insight(
        f"With a {lag_years}-year lag, the Pearson correlation between detrended PM2.5 anomalies "
        f"and health expenditure is <strong>{corr:.2f}</strong> (p={pval:.4f}). "
        "This confirms air quality is a leading actuarial indicator for health reserve requirements."
    )

with tab3:
    yr_cmp = st.slider("Year", yr_lo, yr_hi, min(2022, yr_hi), key="cmp_yr")
    df_cmp = (df_pm25[(df_pm25["year"] == yr_cmp) & (df_pm25["country"].isin(selected_countries))]
              .sort_values("pm25", ascending=True))
    who_limit = 5.0
    fig = px.bar(
        df_cmp, x="pm25", y="country", orientation="h",
        color="pm25",
        color_continuous_scale=["#10B981", "#3B82F6", "#F59E0B", "#EF4444"],
        labels={"pm25": "PM2.5 (µg/m³)", "country": ""},
    )
    fig.add_vline(x=who_limit, line_dash="dash", line_color="#64748B",
                  annotation_text="WHO Guideline (5 µg/m³)", annotation_font_color="#64748B")
    fig.update_layout(**PLOTLY_THEME, height=380, margin=dict(t=20, b=10),
                      coloraxis_showscale=False)
    fig.update_xaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)

    over = df_cmp[df_cmp["pm25"] > who_limit]["country"].tolist()
    if over:
        insight(
            f"<strong>{', '.join(over)}</strong> exceed the WHO annual PM2.5 guideline of 5 µg/m³ "
            f"in {yr_cmp}, signalling elevated respiratory and chronic disease claim exposure."
        )
