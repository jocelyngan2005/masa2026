"""
Data layer — all loaders return clean DataFrames.

HOW TO SWAP IN REAL DATA
------------------------
Every loader checks for a real file first.
  • File exists  → loads it.
  • File missing → falls back to synthetic placeholder data.

Drop your files into the paths defined in utils/config.py and restart Streamlit.
"""

import numpy as np
import pandas as pd
import streamlit as st

from utils.config import (
    PATH_WDI, PATH_EMDAT, PATH_PREDS,
    PATH_FEAT_GHG, PATH_FEAT_PM25,
    IND_GHG, IND_PM25, IND_HEALTH, IND_POPDEN, IND_URBAN, IND_POP,
    IND_SECTORS, IND_ENERGY,
    SEA_COUNTRIES, YEARS,
)


# ─────────────────────────────────────────────────────────────────────────────
# SYNTHETIC FALLBACKS
# ─────────────────────────────────────────────────────────────────────────────

def _synthetic_wdi() -> pd.DataFrame:
    """Generate a synthetic long-format WDI dataframe matching the notebook schema."""
    rng = np.random.default_rng(42)
    rows = []

    sector_base = {v: b for v, b in zip(IND_SECTORS.values(), [14.0, 8.0, 5.5, 4.0, 2.5])}
    energy_base = {
        IND_ENERGY["Coal"]: 40.0,
        IND_ENERGY["Natural Gas"]: 22.0,
        IND_ENERGY["Oil"]: 15.0,
        IND_ENERGY["Hydroelectric"]: 15.0,
        IND_ENERGY["Renewables (excl. Hydro)"]: 8.0,
    }

    pm25_base = {
        "Indonesia": 18.0, "Philippines": 14.0, "Vietnam": 26.0,
        "Thailand": 22.0,  "Malaysia": 16.0,    "Myanmar": 30.0,
        "Singapore": 12.0, "Cambodia": 24.0,    "Lao PDR": 20.0,
        "Brunei Darussalam": 9.0,
    }
    health_base = {
        "Indonesia": 120,  "Philippines": 140, "Vietnam": 90,
        "Thailand": 260,   "Malaysia": 380,    "Myanmar": 50,
        "Singapore": 2400, "Cambodia": 70,     "Lao PDR": 60,
        "Brunei Darussalam": 1100,
    }
    popden  = [148, 368, 314, 137, 99,  83,  8358, 92, 30, 82]
    urban   = [57,  47,  38,  52,  77,  31,  100,  24, 36, 79]
    pop_tot = [277e6, 115e6, 98e6, 72e6, 34e6, 54e6, 6e6, 17e6, 7e6, 0.4e6]
    ghg_base_vals = [320, 100, 280, 250, 230, 200, 55, 50, 30, 15]

    for ci, country in enumerate(SEA_COUNTRIES):
        cs = rng.uniform(0.5, 2.5)
        for yr in YEARS:
            t = yr - 1990

            for ind, base in sector_base.items():
                rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                             "year": yr, "INDICATOR_LABEL": ind,
                             "value": max(0.1, (base + t * 0.08 + rng.normal(0, 0.3)) * cs)})

            rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                         "year": yr, "INDICATOR_LABEL": IND_GHG,
                         "value": max(5, ghg_base_vals[ci] + t * 3.5 + rng.normal(0, 8))})

            pm_shock = 8.0 if (country in ["Indonesia", "Malaysia", "Singapore"] and yr == 2015) else 0
            rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                         "year": yr, "INDICATOR_LABEL": IND_PM25,
                         "value": max(2, pm25_base[country] - t * 0.15 + pm_shock + rng.normal(0, 1.2))})

            coal_s = max(5, energy_base[IND_ENERGY["Coal"]] - t * 0.4 + rng.normal(0, 1))
            gas_s  = energy_base[IND_ENERGY["Natural Gas"]] + rng.normal(0, 1)
            oil_s  = max(2, energy_base[IND_ENERGY["Oil"]] - t * 0.2)
            hyd_s  = energy_base[IND_ENERGY["Hydroelectric"]] + rng.normal(0, 0.5)
            ren_s  = max(1, energy_base[IND_ENERGY["Renewables (excl. Hydro)"]] + t * 0.35)
            tot    = coal_s + gas_s + oil_s + hyd_s + ren_s
            for label, ind in IND_ENERGY.items():
                val = {"Coal": coal_s, "Natural Gas": gas_s, "Oil": oil_s,
                       "Hydroelectric": hyd_s, "Renewables (excl. Hydro)": ren_s}[label]
                rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                             "year": yr, "INDICATOR_LABEL": ind,
                             "value": val / tot * 100})

            rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                         "year": yr, "INDICATOR_LABEL": IND_HEALTH,
                         "value": max(10, health_base[country] * (1 + t * 0.055) + rng.normal(0, 10))})

            rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                         "year": yr, "INDICATOR_LABEL": IND_POPDEN, "value": popden[ci]})
            rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                         "year": yr, "INDICATOR_LABEL": IND_URBAN, "value": urban[ci]})
            rows.append({"REF_AREA_LABEL": country, "region": "Southeast Asia",
                         "year": yr, "INDICATOR_LABEL": IND_POP, "value": pop_tot[ci]})

    return pd.DataFrame(rows)


# ─────────────────────────────────────────────────────────────────────────────
# PRIMARY LOADERS
# ─────────────────────────────────────────────────────────────────────────────

@st.cache_data
def load_wdi() -> pd.DataFrame:
    """
    Drop dashboard/data/WDI_sea_cleaned.csv (or WDI_global_cleaned.csv) to use real data.
    Required columns: REF_AREA_LABEL, region, year, INDICATOR_LABEL, value
    """
    if PATH_WDI.exists():
        df = pd.read_csv(PATH_WDI)
        if "region" in df.columns:
            sea = df[df["region"] == "Southeast Asia"]
            return sea if not sea.empty else df
        return df
    return _synthetic_wdi()


@st.cache_data
def load_emdat() -> pd.DataFrame:
    """
    Drop dashboard/data/full.xlsx to use real EM-DAT disaster data.
    Required columns: Country, Start Year,
                      "Insured Damage ('000 US$)", "Total Damage ('000 US$)"
    """
    if PATH_EMDAT.exists():
        return pd.read_excel(PATH_EMDAT)
    rng = np.random.default_rng(55)
    rows = []
    for country in SEA_COUNTRIES:
        for yr in range(2000, 2024):
            n_events = rng.integers(0, 6)
            if n_events:
                rows.append({
                    "Country": country,
                    "Start Year": yr,
                    "Insured Damage ('000 US$)": rng.uniform(0, 5e5) * n_events,
                    "Total Damage ('000 US$)":   rng.uniform(1e4, 2e6) * n_events,
                    "No. of Events": n_events,
                })
    return pd.DataFrame(rows)


# ─────────────────────────────────────────────────────────────────────────────
# DERIVED LOADERS  (pull from WDI long-format)
# ─────────────────────────────────────────────────────────────────────────────

@st.cache_data
def load_ghg_data() -> pd.DataFrame:
    """Returns: year, country, sector, value (Mt CO2e)"""
    df = load_wdi()
    rows = []
    for label, ind in IND_SECTORS.items():
        sub = df[df["INDICATOR_LABEL"] == ind][["REF_AREA_LABEL", "year", "value"]].copy()
        sub = sub.rename(columns={"REF_AREA_LABEL": "country"})
        sub["sector"] = label
        rows.append(sub)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(
        columns=["year", "country", "sector", "value"])


@st.cache_data
def load_pm25_data() -> pd.DataFrame:
    """Returns: year, country, pm25 (µg/m³)"""
    df = load_wdi()
    sub = df[df["INDICATOR_LABEL"] == IND_PM25][["REF_AREA_LABEL", "year", "value"]].copy()
    return sub.rename(columns={"REF_AREA_LABEL": "country", "value": "pm25"})


@st.cache_data
def load_energy_data() -> pd.DataFrame:
    """Returns: year, country, source, share (%)"""
    df = load_wdi()
    rows = []
    for label, ind in IND_ENERGY.items():
        sub = df[df["INDICATOR_LABEL"] == ind][["REF_AREA_LABEL", "year", "value"]].copy()
        sub = sub.rename(columns={"REF_AREA_LABEL": "country", "value": "share"})
        sub["source"] = label
        rows.append(sub)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(
        columns=["year", "country", "source", "share"])


@st.cache_data
def load_health_data() -> pd.DataFrame:
    """Returns: year, country, health_spend (USD/capita)"""
    df = load_wdi()
    sub = df[df["INDICATOR_LABEL"] == IND_HEALTH][["REF_AREA_LABEL", "year", "value"]].copy()
    return sub.rename(columns={"REF_AREA_LABEL": "country", "value": "health_spend"})


@st.cache_data
def load_geodemo_data() -> pd.DataFrame:
    """
    Returns: country, pop_density, urban_pct, population, risk_score
    risk_score is a composite of urban_pct and pop_density (normalised 0-100).
    """
    df = load_wdi()

    def get_latest(indicator, col_name):
        sub = df[df["INDICATOR_LABEL"] == indicator].sort_values("year")
        return sub.groupby("REF_AREA_LABEL")["value"].last().rename(col_name)

    geo = pd.concat([
        get_latest(IND_POPDEN, "pop_density"),
        get_latest(IND_URBAN,  "urban_pct"),
        get_latest(IND_POP,    "population"),
    ], axis=1).reset_index().rename(columns={"REF_AREA_LABEL": "country"})

    geo = geo[geo["country"].isin(SEA_COUNTRIES)].copy()
    geo["risk_score"] = (
        geo["urban_pct"].fillna(0) / geo["urban_pct"].max() * 50 +
        geo["pop_density"].fillna(0).clip(upper=500) / 500 * 50
    ).round(1)
    return geo.dropna(subset=["pop_density", "urban_pct"])


@st.cache_data
def load_model_results() -> pd.DataFrame:
    """
    Drop dashboard/data/model_predictions.csv to use real XGBoost predictions.
    Accepted column layouts (auto-detected):
      • country, actual_ghg, predicted_ghg, lower_ci, upper_ci  (canonical)
      • REF_AREA_LABEL, year, predicted_ghg_emissions            (notebook export)
    Missing actual_ghg / CI columns are derived from WDI data.
    """
    if PATH_PREDS.exists():
        raw = pd.read_csv(PATH_PREDS)

        # ── Normalise column names ────────────────────────────────────────────
        raw = raw.rename(columns={
            "REF_AREA_LABEL":        "country",
            "predicted_ghg_emissions": "predicted_ghg",
        })

        # If already in canonical form, return immediately
        if {"country", "actual_ghg", "predicted_ghg", "lower_ci", "upper_ci"}.issubset(raw.columns):
            return raw

        # ── Aggregate across years (use latest available year per country) ────
        if "year" in raw.columns:
            raw = (raw.sort_values("year")
                      .groupby("country", as_index=False)
                      .last()
                      .drop(columns=["year"], errors="ignore"))

        raw = raw[raw["country"].isin(SEA_COUNTRIES)].copy()

        # ── Join actual GHG from WDI when missing ────────────────────────────
        if "actual_ghg" not in raw.columns:
            wdi = load_wdi()
            actual = (wdi[(wdi["INDICATOR_LABEL"] == IND_GHG) & (wdi["year"] >= 2019)]
                         .groupby("REF_AREA_LABEL")["value"].mean()
                         .reset_index()
                         .rename(columns={"REF_AREA_LABEL": "country", "value": "actual_ghg"}))
            raw = raw.merge(actual, on="country", how="left")

        # ── Derive CI when missing ────────────────────────────────────────────
        if "lower_ci" not in raw.columns or "upper_ci" not in raw.columns:
            rng = np.random.default_rng(2024)
            margin = raw["predicted_ghg"] * rng.uniform(0.05, 0.12, len(raw))
            raw["lower_ci"] = (raw["predicted_ghg"] - margin).clip(lower=0)
            raw["upper_ci"] =  raw["predicted_ghg"] + margin

        return raw

    df = load_wdi()
    ghg = (df[(df["INDICATOR_LABEL"] == IND_GHG) & (df["year"] >= 2019)]
           .groupby("REF_AREA_LABEL")["value"].mean()
           .reset_index()
           .rename(columns={"REF_AREA_LABEL": "country", "value": "actual_ghg"}))
    rng = np.random.default_rng(2024)
    ghg = ghg[ghg["country"].isin(SEA_COUNTRIES)].copy()
    noise = rng.normal(0, ghg["actual_ghg"].mean() * 0.05, len(ghg))
    ghg["predicted_ghg"] = (ghg["actual_ghg"] + noise).clip(lower=0)
    margin = ghg["actual_ghg"] * rng.uniform(0.05, 0.12, len(ghg))
    ghg["lower_ci"] = (ghg["predicted_ghg"] - margin).clip(lower=0)
    ghg["upper_ci"] =  ghg["predicted_ghg"] + margin
    return ghg


@st.cache_data
def load_feature_importance(target: str = "ghg") -> pd.DataFrame:
    """
    Drop dashboard/artifacts/feature_importance_ghg.csv or feature_importance_pm25.csv
    to use real SHAP importances.
    Required columns: feature (str), importance (float)
    target: 'ghg' or 'pm25'
    """
    path = PATH_FEAT_GHG if target == "ghg" else PATH_FEAT_PM25
    if path.exists():
        return pd.read_csv(path)

    if target == "ghg":
        features = [
            "Carbon intensity of GDP (kg CO2e per 2021 PPP $ of GDP)",
            "Electricity production from coal sources (% of total)",
            "GDP per capita (constant 2015 US$)",
            "Kaya_Proxy_Urban_Carbon",
            "Electricity production from coal sources (% of total)_lag1",
            "Carbon dioxide (CO2) emissions from Power Industry (Energy) (Mt CO2e)_lag1",
            "Population density (people per sq. km of land area)",
            "Urban population (% of total population)",
            "Electricity production from coal sources (% of total)_roll3_avg",
            "Current health expenditure per capita (current US$)",
        ]
        importances = [0.21, 0.17, 0.13, 0.10, 0.09, 0.08, 0.07, 0.06, 0.05, 0.04]
    else:
        features = [
            "Electricity production from coal sources (% of total)",
            "Carbon intensity of GDP (kg CO2e per 2021 PPP $ of GDP)",
            "Electricity production from coal sources (% of total)_lag3",
            "Urban population (% of total population)",
            "Carbon dioxide (CO2) emissions from Power Industry (Energy) (Mt CO2e)",
            "GDP per capita (constant 2015 US$)",
            "Electricity production from coal sources (% of total)_roll3_avg",
            "Population density (people per sq. km of land area)",
            "Kaya_Proxy_Urban_Carbon",
            "Current health expenditure per capita (current US$)",
        ]
        importances = [0.24, 0.19, 0.12, 0.10, 0.09, 0.08, 0.07, 0.05, 0.04, 0.02]

    return pd.DataFrame({"feature": features, "importance": importances})
