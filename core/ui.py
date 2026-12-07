"""Style et petits composants communs à toutes les pages."""
from html import escape as esc
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:wght@600;700&display=swap');

:root {
  --ink: #1f2421;
  --muted: #5f665f;
  --line: #e3ded3;
  --paper: #faf8f3;
  --card: #ffffff;
  --accent: #9c4a2f;
  --accent-soft: #f3e6df;
}

html, body, .stApp, [class*="css"] { font-family: 'Inter', sans-serif; color: var(--ink); }
.stApp { background: var(--paper); }
.block-container { max-width: 1180px; padding-top: 2.5rem; padding-bottom: 4rem; }

h1, h2, h3 { font-family: 'Source Serif 4', Georgia, serif !important; color: var(--ink); letter-spacing: -0.01em; }
h2 { font-size: 1.55rem !important; margin-top: 0.5rem; }
h3 { font-size: 1.2rem !important; }
h4 { font-size: 1rem !important; font-weight: 600 !important; }

footer, #MainMenu { visibility: hidden; }
hr { border: none; border-top: 1px solid var(--line); margin: 2rem 0; }

section[data-testid="stSidebar"] { background: #f1ede4; border-right: 1px solid var(--line); }

/* Titre de page */
.page-head { border-bottom: 2px solid var(--ink); padding-bottom: 1rem; margin-bottom: 1.8rem; }
.page-head .kicker { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--accent); font-weight: 600; margin-bottom: 0.4rem; }
.page-head h1 { font-size: 2.4rem; margin: 0; line-height: 1.15; }
.page-head p { color: var(--muted); font-size: 1.05rem; margin: 0.7rem 0 0 0; max-width: 46rem; line-height: 1.55; }

/* Indicateurs */
[data-testid="stMetric"] { background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 14px 18px; }
[data-testid="stMetricLabel"] p { color: var(--muted); font-size: 0.85rem; }
[data-testid="stMetricValue"] { font-family: 'Source Serif 4', Georgia, serif; font-size: 1.8rem; }

/* Boutons */
.stButton > button { border-radius: 6px; font-weight: 500; border: 1px solid var(--ink); background: var(--card); color: var(--ink); }
.stButton > button:hover { border-color: var(--accent); color: var(--accent); }
.stButton > button[kind="primary"] { background: var(--accent); border-color: var(--accent); color: #fff; }
.stButton > button[kind="primary"]:hover { background: #7f3a23; border-color: #7f3a23; color: #fff; }

/* Champs */
[data-baseweb="select"] > div, .stTextInput input { border-radius: 6px !important; background: var(--card) !important; }
[data-testid="stExpander"] { background: var(--card); border: 1px solid var(--line); border-radius: 6px; }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 6px; }

/* Résultat d'un algorithme */
.res { background: var(--card); border: 1px solid var(--line); border-left: 4px solid var(--accent); border-radius: 6px; padding: 14px 16px; height: 100%; }
.res.none { border-left-color: #b9b4a8; color: var(--muted); }
.res-label { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.1em; font-weight: 600; color: var(--muted); }
.res-path { font-size: 1rem; margin: 0.4rem 0; line-height: 1.45; }
.res-detail { font-size: 0.85rem; color: var(--muted); }

/* Encadré */
.note { background: var(--accent-soft); border-left: 3px solid var(--accent); padding: 12px 16px; border-radius: 4px; margin: 0.8rem 0; line-height: 1.55; font-size: 0.95rem; }
.note.plain { background: #f1ede4; border-left-color: #8a8577; }

/* Classement */
.rank { background: var(--card); border: 1px solid var(--line); border-radius: 6px; padding: 16px; text-align: left; }
.rank .n { font-family: 'Source Serif 4', Georgia, serif; font-size: 2rem; color: var(--accent); line-height: 1; }
.rank .city { font-weight: 600; margin-top: 0.4rem; }
.rank .sub { color: var(--muted); font-size: 0.85rem; }

.small { color: var(--muted); font-size: 0.85rem; }
</style>
"""

ALGO_COLORS = {"BFS": "#3b6ea5", "DFS": "#7a6a9a", "UCS": "#4f7a4a",
               "A*": "#9c4a2f", "Greedy": "#c08a2b", "IDA*": "#2f7f86"}


def setup(title: str):
    """À appeler en premier dans chaque page."""
    st.set_page_config(page_title=f"{title} | Smart Tourist Planner", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)


def header(title: str, lead: str = "", kicker: str = "Smart Tourist Planner"):
    lead_html = f"<p>{esc(lead)}</p>" if lead else ""
    st.markdown(
        f'<div class="page-head"><div class="kicker">{esc(kicker)}</div>'
        f"<h1>{esc(title)}</h1>{lead_html}</div>",
        unsafe_allow_html=True,
    )


def section(title: str, text: str = ""):
    st.subheader(title)
    if text:
        st.write(text)


def result(label: str, path: str = "", detail: str = "", found: bool = True, color: str = None):
    color = color or ALGO_COLORS.get(label, "#9c4a2f")
    cls = "res" if found else "res none"
    body = esc(path) if found else "Aucun chemin trouvé"
    st.markdown(
        f'<div class="{cls}" style="border-left-color:{color if found else "#b9b4a8"}">'
        f'<div class="res-label">{esc(label)}</div>'
        f'<div class="res-path">{body}</div>'
        f'<div class="res-detail">{esc(detail)}</div></div>',
        unsafe_allow_html=True,
    )


def note(text: str, plain: bool = False):
    cls = "note plain" if plain else "note"
    st.markdown(f'<div class="{cls}">{text}</div>', unsafe_allow_html=True)


def rank_card(rank: int, city: str, sub: str):
    st.markdown(
        f'<div class="rank"><div class="n">{rank}</div>'
        f'<div class="city">{esc(str(city))}</div><div class="sub">{esc(sub)}</div></div>',
        unsafe_allow_html=True,
    )


def footer(text: str):
    st.divider()
    st.markdown(f'<div class="small">{text}</div>', unsafe_allow_html=True)
