"""Page — XGBoost Predictive Model (standalone Streamlit page)."""

import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.config import SEA_COUNTRIES
from utils.data_loaders import load_model_results, load_feature_importance
from utils.ui_helpers import PLOTLY_THEME, inject_css, insight

inject_css()

# ── Read shared filters ───────────────────────────────────────────────────────
selected_countries = st.session_state.get("selected_countries") or SEA_COUNTRIES[:5]

# ── Load data ─────────────────────────────────────────────────────────────────
df_model     = load_model_results()
df_feat_ghg  = load_feature_importance("ghg")
df_feat_pm25 = load_feature_importance("pm25")

# ── Render ────────────────────────────────────────────────────────────────────
st.title("XGBoost Predictive Model")
st.caption("2024 GHG forecast with confidence intervals — trained on 1990–2023 WDI panel data.")

tab1, tab2, tab3 = st.tabs(["Predictions vs Actual", "Feature Importance", "Prediction Table"])

with tab1:
    df_m = df_model[df_model["country"].isin(selected_countries)].sort_values("actual_ghg")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_m["country"], y=df_m["actual_ghg"],
        mode="markers", marker=dict(color="#3B82F6", size=12, symbol="circle"),
        name="Actual GHG",
    ))
    countries = df_m["country"].tolist()
    fig.add_trace(go.Scatter(
        x=countries + countries[::-1],
        y=list(df_m["upper_ci"]) + list(df_m["lower_ci"])[::-1],
        fill="toself", fillcolor="rgba(245,158,11,0.12)",
        line=dict(color="rgba(0,0,0,0)"),
        name="95% CI",
    ))
    fig.add_trace(go.Scatter(
        x=df_m["country"], y=df_m["predicted_ghg"],
        mode="markers+lines",
        marker=dict(color="#F59E0B", size=10, symbol="diamond"),
        line=dict(color="#F59E0B", dash="dot", width=1.5),
        name="Predicted GHG",
    ))
    fig.update_layout(**PLOTLY_THEME, height=420, margin=dict(t=20, b=10),
                      legend=dict(orientation="h", y=-0.2))
    fig.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)

    mae  = np.abs(df_m["actual_ghg"] - df_m["predicted_ghg"]).mean()
    rmse = np.sqrt(((df_m["actual_ghg"] - df_m["predicted_ghg"]) ** 2).mean())
    m1, m2, m3 = st.columns(3)
    m1.metric("MAE (Mt CO₂e)",         f"{mae:.2f}")
    m2.metric("RMSE (Mt CO₂e)",        f"{rmse:.2f}")
    m3.metric("Countries in forecast", len(df_m))

    insight(
        "The XGBoost model captures non-linear interactions between carbon intensity, "
        "GDP per capita, and energy mix. Confidence intervals widen for countries with "
        "sparse historical data or high volatility (e.g., Myanmar)."
    )

with tab2:
    feat_target = st.radio("Model target", ["GHG Emissions", "PM2.5 Exposure"],
                           horizontal=True, key="feat_radio")
    df_feat = df_feat_ghg if feat_target == "GHG Emissions" else df_feat_pm25

    fig = px.bar(
        df_feat.sort_values("importance"),
        x="importance", y="feature", orientation="h",
        color="importance",
        color_continuous_scale=["#DBEAFE", "#3B82F6", "#F59E0B", "#EF4444"],
        labels={"importance": "SHAP Importance (mean |SHAP|)", "feature": ""},
    )
    fig.add_vline(x=df_feat["importance"].mean(), line_dash="dash",
                  line_color="#64748B", annotation_text="Mean",
                  annotation_font_color="#64748B")
    fig.update_layout(**PLOTLY_THEME, height=420, margin=dict(t=20, b=10),
                      coloraxis_showscale=False)
    fig.update_xaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig, use_container_width=True)
    insight(
        "<strong>Carbon Intensity of GDP</strong> and <strong>Coal Electricity Share</strong> "
        "are the two highest SHAP-gain features, confirming that decarbonisation pace is the "
        "single biggest lever. Lagged coal and engineered Kaya proxy features also rank highly."
    )

with tab3:
    df_table = df_model[df_model["country"].isin(selected_countries)].copy()
    df_table["Error (Mt)"] = (df_table["predicted_ghg"] - df_table["actual_ghg"]).round(2)
    df_table["Error (%)"]  = ((df_table["Error (Mt)"] / df_table["actual_ghg"]) * 100).round(2)
    df_table["Within CI"]  = df_table.apply(
        lambda r: "Yes" if r["lower_ci"] <= r["actual_ghg"] <= r["upper_ci"] else "No", axis=1,
    )
    st.dataframe(
        df_table[["country", "actual_ghg", "predicted_ghg", "lower_ci", "upper_ci",
                  "Error (Mt)", "Error (%)", "Within CI"]].round(2),
        use_container_width=True, hide_index=True,
    )
