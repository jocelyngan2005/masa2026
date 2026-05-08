"""
UI helpers — shared theme, CSS injection, and HTML component builders.
"""

import streamlit as st

PLOTLY_THEME = dict(
    template="plotly_white",
    paper_bgcolor="#FFFFFF",
    plot_bgcolor="#F8FAFC",
    font=dict(color="#1E293B", family="Inter, sans-serif"),
)

_CSS = """
<style>
@import url('https://fonts.googleapis.com/icon?family=Material+Icons');
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
/* ---- palette ---- */
:root {
    --bg:      #FFFFFF;
    --surface: #F8FAFC;
    --border:  #E2E8F0;
    --text:    #1E293B;
    --muted:   #64748B;
    --black:    #000000;
    --green:   #10B981;
    --amber:   #F59E0B;
    --red:     #EF4444;
    --sidebar: #F1F5F9;
}

/* ---- global ---- */
.stApp { background: var(--bg) !important; font-family: 'Inter', sans-serif !important; }
.block-container { padding-top: 3.5rem !important; max-width: 1400px; }
h1, h2, h3 { color: var(--text) !important; font-family: 'Inter', sans-serif !important; }
p, span, div { font-family: 'Inter', sans-serif; }

/* ---- kpi card ---- */
.kpi-card {
    background: var(--bg);
    border-radius: 10px;
    padding: 18px 20px;
    margin: 2px 1px;
    border: 1px solid var(--border);
    border-top: 3px solid var(--black);
    box-shadow: 0 1px 6px rgba(0,0,0,0.05);
}
.kpi-card.warn   { border-top-color: var(--amber); }
.kpi-card.danger { border-top-color: var(--red);   }
.kpi-card.good   { border-top-color: var(--green); }

.kpi-header { display: flex; align-items: center; gap: 6px; margin-bottom: 8px; }
.kpi-icon   {
    font-size: 1rem !important;
    color: var(--black);
    background: #F1F5F9;
    border-radius: 6px;
    padding: 4px;
    line-height: 1;
}
.kpi-card.warn   .kpi-icon { color: var(--amber); background: #FFFBEB; }
.kpi-card.danger .kpi-icon { color: var(--red);   background: #FEF2F2; }
.kpi-card.good   .kpi-icon { color: var(--green); background: #ECFDF5; }

.kpi-label {
    color: var(--muted);
    font-size: 0.73rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.07em;
}
.kpi-value {
    color: var(--text);
    font-size: 1.85rem;
    font-weight: 700;
    line-height: 1;
    margin-bottom: 6px;
}
.kpi-delta  { font-size: 0.78rem; }
.delta-up   { color: var(--red);   font-weight: 500; }
.delta-down { color: var(--green); font-weight: 500; }

/* ---- section title ---- */
.section-title {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--text);
    border-bottom: 1px solid var(--border);
    padding-bottom: 8px;
    margin-bottom: 14px;
    text-transform: uppercase;
    letter-spacing: 0.07em;
}
.section-title .material-icons {
    font-size: 1rem !important;
    color: var(--black);
}

/* ---- insight box ---- */
.insight-box {
    background: #F8FAFC;
    border-radius: 8px;
    padding: 12px 16px;
    border-left: 3px solid var(--black);
    margin: 10px 0;
    color: var(--text);
    font-size: 0.85rem;
    line-height: 1.65;
    display: flex;
    gap: 10px;
    align-items: flex-start;
}
.insight-box .material-icons {
    font-size: 1.1rem !important;
    color: var(--black);
    flex-shrink: 0;
    margin-top: 1px;
}

/* ---- sidebar ---- */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text) !important; }
[data-testid="stSidebar"] .stRadio > label { font-size: 0.8rem !important; font-weight: 600 !important; color: var(--muted) !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label { font-size: 0.875rem !important; font-weight: 500 !important; color: var(--text) !important; padding: 5px 0 !important; }
[data-testid="stSidebar"] hr { border-color: var(--border) !important; opacity: 1 !important; }
[data-testid="stSidebar"] .stSuccess { background: #ECFDF5 !important; border: 1px solid #A7F3D0 !important; border-radius: 8px !important; }
[data-testid="stSidebar"] .stWarning { background: #FFFBEB !important; border: 1px solid #FDE68A !important; border-radius: 8px !important; }

/* ---- brand ---- */
.brand-block {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 4px 0 10px 0;
}
.brand-icon {
    background: var(--black);
    color: #FFFFFF !important;
    border-radius: 8px;
    padding: 6px;
    font-size: 1.2rem !important;
    line-height: 1;
}
.brand-name  { font-size: 1rem;  font-weight: 700; color: var(--text); }
.brand-sub   { font-size: 0.72rem; color: var(--muted); font-weight: 500; letter-spacing: 0.04em; }

/* ---- tabs ---- */
.stTabs [data-baseweb="tab-list"] {
    gap: 2px;
    border-bottom: 0 !important;
    background: transparent !important;
}
.stTabs [data-baseweb="tab"] {
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    color: var(--muted) !important;
    padding: 8px 16px !important;
    border-radius: 6px 6px 0 0 !important;
    background: transparent !important;
    border-bottom: 2px solid transparent !important;
}
.stTabs [aria-selected="true"] {
    color: var(--black) !important;
    border-bottom: 2px solid var(--black) !important;
    background: transparent !important;
    font-weight: 600 !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    height: 0 !important;
    background: transparent !important;
}

/* ---- native st.metric ---- */
[data-testid="stMetric"] {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 18px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-size: 0.73rem !important; font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
[data-testid="stMetricValue"] { color: var(--text) !important; font-size: 1.6rem !important; font-weight: 700 !important; }

/* ---- dataframe ---- */
[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; border: 1px solid var(--border); }

/* ---- divider ---- */
hr { border-color: var(--border) !important; opacity: 1 !important; }

/* ---- page title (st.title / st.caption) ---- */
h1 { font-size: 1.7rem !important; font-weight: 700 !important; color: var(--text) !important; margin-bottom: 2px !important; }
[data-testid="stCaptionContainer"] p { color: var(--muted) !important; font-size: 0.85rem !important; margin-top: 0 !important; }
</style>
"""


def inject_css() -> None:
    st.html(_CSS)


_ICON_MAP: dict[str, str] = {
    "warn":   "trending_up",
    "danger": "warning",
    "good":   "eco",
    "":       "show_chart",
}


def kpi(label: str, value: str, delta: float,
        delta_label: str = "vs prior year", card_class: str = "") -> str:
    sign  = "▲" if delta >= 0 else "▼"
    color = "delta-up" if delta >= 0 else "delta-down"
    icon  = _ICON_MAP.get(card_class, "show_chart")
    return f"""
<div class="kpi-card {card_class}">
  <div class="kpi-header">
    <span class="material-icons kpi-icon">{icon}</span>
    <span class="kpi-label">{label}</span>
  </div>
  <div class="kpi-value">{value}</div>
  <div class="kpi-delta">
    <span class="{color}">{sign} {abs(delta):.1f}% {delta_label}</span>
  </div>
</div>"""


def section(title: str, icon: str = "bar_chart") -> None:
    st.markdown(
        f'<div class="section-title">'
        f'<span class="material-icons">{icon}</span>{title}'
        f'</div>',
        unsafe_allow_html=True,
    )


def insight(text: str) -> None:
    st.markdown(
        f'<div class="insight-box">'
        f'<span class="material-icons">lightbulb</span>'
        f'<div>{text}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
