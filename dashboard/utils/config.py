"""
Configuration — paths, indicator names, and shared constants.
Edit only this file when swapping in real data or model files.
"""

from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# PATH CONFIG
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).parent.parent   # dashboard/
DATA_DIR  = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
ARTIF_DIR = BASE_DIR / "artifacts"

# Primary dataset (long-format WDI, directly from notebook export)
# Columns: REF_AREA_LABEL, region, year, INDICATOR_LABEL, value
PATH_WDI = DATA_DIR / "WDI_sea_cleaned.csv"

# EM-DAT disaster / insurance claims dataset
# Columns include: Country, Start Year,
#                  "Insured Damage ('000 US$)", "Total Damage ('000 US$)"
PATH_EMDAT = DATA_DIR / "full.xlsx"

# Derived/pre-aggregated CSVs
# Columns: country, actual_ghg, predicted_ghg, lower_ci, upper_ci, actual_pm25, predicted_pm25
PATH_PREDS = DATA_DIR / "model_predictions.csv"

# Feature importance CSVs — columns: feature (str), importance (float)
PATH_FEAT_GHG  = ARTIF_DIR / "feature_importance_ghg.csv"
PATH_FEAT_PM25 = ARTIF_DIR / "feature_importance_pm25.csv"

# Trained model files
PATH_MODEL_GHG  = MODEL_DIR / "xgb_ghg.joblib"
PATH_MODEL_PM25 = MODEL_DIR / "refined_pm25_xgboost.joblib"
PATH_FEAT_COLS  = ARTIF_DIR / "feature_columns.json"

# ─────────────────────────────────────────────────────────────────────────────
# INDICATOR NAMES (exact strings from the notebook)
# ─────────────────────────────────────────────────────────────────────────────
IND_GHG    = "Total greenhouse gas emissions including LULUCF (Mt CO2e)"
IND_PM25   = "PM2.5 air pollution, mean annual exposure (micrograms per cubic meter)"
IND_HEALTH = "Current health expenditure per capita (current US$)"
IND_POPDEN = "Population density (people per sq. km of land area)"
IND_URBAN  = "Urban population (% of total population)"
IND_POP    = "Population, total"

IND_SECTORS = {
    "Power Industry":       "Carbon dioxide (CO2) emissions from Power Industry (Energy) (Mt CO2e)",
    "Industrial Processes": "Carbon dioxide (CO2) emissions from Industrial Processes (Mt CO2e)",
    "Transport":            "Carbon dioxide (CO2) emissions from Transport (Energy) (Mt CO2e)",
    "Agriculture":          "Carbon dioxide (CO2) emissions from Agriculture (Mt CO2e)",
    "Buildings":            "Carbon dioxide (CO2) emissions from Building (Energy) (Mt CO2e)",
}

IND_ENERGY = {
    "Coal":                     "Electricity production from coal sources (% of total)",
    "Natural Gas":              "Electricity production from natural gas sources (% of total)",
    "Oil":                      "Electricity production from oil sources (% of total)",
    "Hydroelectric":            "Electricity production from hydroelectric sources (% of total)",
    "Renewables (excl. Hydro)": "Electricity production from renewable sources, excluding hydroelectric (% of total)",
}

# ─────────────────────────────────────────────────────────────────────────────
# DOMAIN CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
SEA_COUNTRIES = [
    "Indonesia", "Philippines", "Vietnam", "Thailand", "Malaysia",
    "Myanmar", "Singapore", "Cambodia", "Lao PDR", "Brunei Darussalam",
]

SECTORS        = list(IND_SECTORS.keys())
ENERGY_SOURCES = list(IND_ENERGY.keys())
YEARS          = list(range(1990, 2025))
