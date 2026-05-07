# MASA 2026 – Climate Risk Intelligence Dashboard

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## How to swap in real data (no code changes needed)

Drop your files into the paths below and restart Streamlit.
The app auto-detects each file and switches from synthetic placeholders to real data.

```
dashboard/
  data/
    WDI_sea_cleaned.csv        ← export of df_sea_cleaned from notebook (long format)
    full.xlsx                  ← EM-DAT disaster dataset used in notebook cell 40+
    model_predictions.csv      ← XGBoost 2019+ test predictions per country
  models/
    xgb_ghg.joblib             ← trained model_ghg from notebook cell 26
    refined_pm25_xgboost.joblib← trained model_pm25 / pm25_models[0.5] from cell 42
  artifacts/
    feature_importance_ghg.csv ← SHAP importances for GHG model (cell 27)
    feature_importance_pm25.csv← SHAP importances for PM2.5 model (cell 27)
    feature_columns.json       ← ordered list of the `features` variable (cell 24/29)
```

## File schemas

### WDI_sea_cleaned.csv
Exact output of `df_sea_cleaned.to_csv(...)` from the notebook.
```
REF_AREA_LABEL, region, year, INDICATOR_LABEL, value
Indonesia, Southeast Asia, 2000, PM2.5 air pollution..., 24.3
...
```

### model_predictions.csv
One row per country, output of model_ghg.predict() on 2019+ test set.
```
country, actual_ghg, predicted_ghg, lower_ci, upper_ci
Indonesia, 320.5, 315.2, 298.0, 332.0
...
```

### feature_importance_ghg.csv / feature_importance_pm25.csv
Output of SHAP summary_plot data from notebook cell 27.
```
feature, importance
Electricity production from coal sources (% of total), 0.24
Carbon intensity of GDP..., 0.19
...
```
