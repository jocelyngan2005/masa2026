# MASA 2026 – Climate Risk Intelligence Dashboard

A multi-page Streamlit dashboard for reinsurance decision support, focused on Southeast Asia climate risk. Built on World Bank WDI and EM-DAT data with XGBoost predictive models trained in the accompanying notebook.

## Quick Start

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

The app runs entirely on synthetic fallback data out of the box — no data files required. Drop in real files (see below) and restart to switch to live data.

## Project Structure

```
masa2026/
├── MASA_Hackathon_Prelims.ipynb   ← EDA, feature engineering, model training
└── dashboard/
    ├── app.py                     ← Entry point: page config, shared sidebar, navigation
    ├── requirements.txt
    ├── pages/
    │   ├── overview.py            ← Executive Overview (KPIs, risk trend, country scorecard)
    │   ├── sectoral_emissions.py  ← Sectoral GHG heatmap, time series, composition
    │   ├── air_quality.py         ← PM2.5 trends, health spend correlation, disaster losses
    │   ├── energy_transition.py   ← Coal-to-renewables tracker, crossover detection, 2030 stress test
    │   ├── geographic_risk.py     ← Choropleth map, disaster damage, country comparisons
    │   ├── predictive_model.py    ← XGBoost predictions, confidence intervals, SHAP importances
    │   └── scenario_simulator.py  ← Interactive 2030 scenario builder with risk gauge
    ├── utils/
    │   ├── config.py              ← All file paths and indicator name constants
    │   ├── data_loaders.py        ← Cached loaders (real file → synthetic fallback)
    │   └── ui_helpers.py          ← CSS injection, KPI cards, section headers
    ├── data/
    │   ├── WDI_sea_cleaned.csv
    │   ├── full.xlsx
    │   └── model_predictions.csv
    ├── models/
    │   ├── xgb_ghg.joblib
    │   └── refined_pm25_xgboost.joblib
    └── artifacts/
        ├── feature_importance_ghg.csv
        └── feature_importance_pm25.csv
```

## Dashboard Pages

| Page | Description |
|------|-------------|
| **Executive Overview** | KPI cards (GHG, PM2.5, coal share, renewables), dual-axis risk trend, country risk heatmap and scorecard |
| **Sectoral Emissions** | Sector × year heatmap, per-sector time series, stacked country composition |
| **Air Quality & Health** | PM2.5 trends by country, health expenditure correlation, disaster insured-loss overlay |
| **Energy Transition** | Energy mix area chart, coal vs renewables crossover detection, interactive 2030 mix stress test |
| **Geographic Risk** | Choropleth map of PM2.5/GHG, disaster damage bar charts, country comparison scatter |
| **Predictive Model** | XGBoost actual vs predicted with confidence intervals, SHAP feature importance for GHG and PM2.5 |
| **Scenario Simulator** | 9-parameter 2030 scenario builder → GHG/PM2.5 trajectories vs BAU baseline + composite risk gauge |

## Shared Filters

The sidebar on every page exposes:
- **Countries** — multiselect from all 10 SEA countries (Indonesia, Philippines, Vietnam, Thailand, Malaysia, Myanmar, Singapore, Cambodia, Lao PDR, Brunei Darussalam)
- **Year Range** — slider from 1990 to 2024

Filter state is stored in `st.session_state` and read by each page.

## Swapping in Real Data

Drop files into the paths below and restart Streamlit. Each loader checks for the file first and falls back to synthetic data if absent.

```
dashboard/
  data/
    WDI_sea_cleaned.csv          ← df_sea_cleaned from notebook (long format)
    full.xlsx                    ← EM-DAT disaster dataset (notebook cell 40+)
    model_predictions.csv        ← XGBoost 2019+ test predictions per country
  models/
    xgb_ghg.joblib               ← trained GHG model from notebook
    refined_pm25_xgboost.joblib  ← trained PM2.5 model from notebook
  artifacts/
    feature_importance_ghg.csv   ← SHAP importances for GHG model (cell 27)
    feature_importance_pm25.csv  ← SHAP importances for PM2.5 model (cell 27)
```

All paths are defined in `dashboard/utils/config.py` — edit only that file when changing paths.

## File Schemas

### WDI_sea_cleaned.csv
Long-format export of `df_sea_cleaned` from the notebook.
```
REF_AREA_LABEL, region, year, INDICATOR_LABEL, value
Indonesia, Southeast Asia, 2000, PM2.5 air pollution..., 24.3
```

### model_predictions.csv
One row per country. Accepts two layouts (auto-detected):
- Canonical: `country, actual_ghg, predicted_ghg, lower_ci, upper_ci`
- Notebook export: `REF_AREA_LABEL, year, predicted_ghg_emissions`

Missing `actual_ghg` is joined from WDI; missing CI columns are derived automatically.

### feature_importance_ghg.csv / feature_importance_pm25.csv
SHAP summary data from notebook cell 27.
```
feature, importance
Electricity production from coal sources (% of total), 0.24
Carbon intensity of GDP..., 0.19
```

## Dependencies

```
streamlit>=1.35.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.18.0
scipy>=1.11.0
openpyxl>=3.1.0
xgboost>=2.0.0
scikit-learn>=1.3.0
joblib>=1.3.0
shap>=0.44.0
```
