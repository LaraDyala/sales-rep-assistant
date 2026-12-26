# ui/theme.py – DESIGN TOKENS, custom CSS, chart styling and number formats.
# Colours are chosen in DESIGN.md; contrast pairs are checked there (WCAG AA ≥ 4.5:1 for text).
import streamlit as st

from ui.i18n import lang

TOKENS = {
    "light": {
        "bg": "#F6F7F9", "surface": "#FFFFFF", "surface_alt": "#F1F3F6",
        "text": "#111827", "text_2": "#4B5563", "text_3": "#5B6472",
        "border": "#E5E7EB", "grid": "#EEF0F3", "axis": "#C9CED6",
        "primary": "#0B7A6F", "primary_soft": "#E6F4F2", "on_primary": "#FFFFFF",
        "series_1": "#0E9384", "series_2": "#F47230", "series_3": "#6A4CE2",
        "profit": "#0E9384", "loss": "#DC3C3D", "neutral": "#C9CED6",
        "profit_text": "#067A6D", "loss_text": "#B42318",
        "good_bg": "#ECFDF3", "good_fg": "#05603A", "good_line": "#12B76A",
        "warn_bg": "#FFFAEB", "warn_fg": "#93370D", "warn_line": "#F79009",
        "crit_bg": "#FEF3F2", "crit_fg": "#912018", "crit_line": "#F04438",
    },
    "dark": {
        "bg": "#0D1117", "surface": "#161B22", "surface_alt": "#1C222B",
        "text": "#E6EDF3", "text_2": "#A7B0BD", "text_3": "#939DAA",
        "border": "#2A313C", "grid": "#232A33", "axis": "#3A424E",
        "primary": "#2BB3A3", "primary_soft": "#12312E", "on_primary": "#0D1117",
        "series_1": "#1FA898", "series_2": "#E76624", "series_3": "#9887EF",
        "profit": "#1FA898", "loss": "#EB6263", "neutral": "#3A424E",
        "profit_text": "#3CC7B4", "loss_text": "#F97066",
        "good_bg": "#0C2A1D", "good_fg": "#6CE9A6", "good_line": "#32D583",
        "warn_bg": "#2A1F0A", "warn_fg": "#FEC84B", "warn_line": "#FDB022",
        "crit_bg": "#2B1211", "crit_fg": "#FDA29B", "crit_line": "#F97066",
    },
}

FONT = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"


def mode():
    """'light' or 'dark' – what the viewer has selected in Streamlit's settings."""
    theme = getattr(st.context, "theme", None)
    return "dark" if theme is not None and theme.get("type") == "dark" else "light"


def tokens():
    return TOKENS[mode()]


# ---------- number formats per language ----------
def _group(number, decimals=0):
    """1234567.8 -> '1,234,568' (en) or '1 234 568' (pl, uk) – thin no-break space as separator."""
    text = f"{number:,.{decimals}f}"
    if lang() == "en":
        return text
    return text.replace(",", "\u202f").replace(".", ",")


def money(value, compact=False):
    """Dollar amount: $12,345 / 12 345 $; compact: $2.3M / 2,3 mln $."""
    if value is None:
        return "—"
    sign = "−" if value < 0 else ""
    value = abs(value)
    if compact and value >= 1000:
        units = {"en": ["K", "M"], "pl": ["tys.", "mln"], "uk": ["тис.", "млн"]}[lang()]
        number, unit = (value / 1_000_000, units[1]) if value >= 1_000_000 else (value / 1000, units[0])
        body = _group(number, 1 if number < 100 else 0)
        return f"{sign}${body}{unit}" if lang() == "en" else f"{sign}{body} {unit} $"
    body = _group(value)
    return f"{sign}${body}" if lang() == "en" else f"{sign}{body} $"


def pct(value, decimals=1, signed=False):
    """12.5 -> '12.5%' (en) / '12,5 %' (pl, uk – these languages put a space before %)."""
    if value is None:
        return "—"
    sign = "+" if signed and value > 0 else ("−" if value < 0 else "")
    space = "" if lang() == "en" else "\u00a0"
    return f"{sign}{_group(abs(value), decimals)}{space}%"


def pct_suffix():
    """Suffix for axis ticks and sliders: '%' in English, '\u00a0%' in Polish and Ukrainian."""
    return "%" if lang() == "en" else "\u00a0%"


def share(value):
    """0.3 -> '30%' – for discounts and risk stored as a share of 1."""
    return pct(value * 100, 0)


def count(value):
    return _group(value)


# ---------- charts (Plotly) ----------
def chart_layout(height=300, **extra):
    """Shared Plotly layout: transparent background, hairline grid, Inter, no chart junk."""
    tk = tokens()
    layout = dict(
        height=height,
        margin=dict(l=4, r=16, t=8, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=14, color=tk["text_2"]),
        hoverlabel=dict(bgcolor=tk["surface"], bordercolor=tk["border"],
                        font=dict(family=FONT, size=13, color=tk["text"])),
        showlegend=False,
        bargap=0.45,
    )
    layout.update(extra)
    return layout


def axis(**extra):
    tk = tokens()
    base = dict(gridcolor=tk["grid"], zerolinecolor=tk["axis"], zerolinewidth=1,
                linecolor=tk["axis"], tickfont=dict(color=tk["text_2"]), title=None,
                showline=False, ticks="", automargin=True, ticklabelstandoff=8)
    base.update(extra)
    return base


CHART_CONFIG = {"displayModeBar": False, "responsive": True}

BAR_GAP = 0.5            # with 44 px per row this leaves 22 px bars (dataviz rule: thin marks ≤ 24 px)


def bar_height(rows):
    """Height of a horizontal bar chart: 44 px per row plus room for the margins."""
    return rows * 44 + 16


# ---------- custom CSS ----------
def inject_css():
    tk = tokens()
    st.markdown(f"""
<style>
:root {{
  --sra-surface: {tk["surface"]}; --sra-surface-alt: {tk["surface_alt"]};
  --sra-text: {tk["text"]}; --sra-text-2: {tk["text_2"]}; --sra-text-3: {tk["text_3"]};
  --sra-border: {tk["border"]}; --sra-primary: {tk["primary"]}; --sra-primary-soft: {tk["primary_soft"]};
}}
/* text on the primary button: white in light mode, near-black in dark mode (7.3 : 1 on #2BB3A3) */
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primary"] p {{ color: {tk["on_primary"]} !important; }}

/* page rhythm: 8-pt grid, comfortable reading width */
.block-container {{ padding-top: 2.5rem; padding-bottom: 4rem; max-width: 1240px; }}
h1, h2, h3 {{ letter-spacing: -0.01em; }}

/* page header */
.sra-eyebrow {{ font-size: 0.75rem; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase;
               color: var(--sra-primary); margin-bottom: 0.25rem; }}
.sra-title {{ font-size: 2rem; font-weight: 700; line-height: 1.2; color: var(--sra-text); margin: 0 0 0.5rem; }}
.sra-lead {{ font-size: 1.0625rem; color: var(--sra-text-2); margin: 0 0 1.5rem; max-width: 62ch; }}

/* section heading inside a card */
.sra-h {{ font-size: 1.0625rem; font-weight: 600; color: var(--sra-text); margin: 0; }}
.sra-sub {{ font-size: 0.875rem; color: var(--sra-text-3); margin: 0.125rem 0 0.75rem; }}

/* KPI tiles (st.metric with border) */
[data-testid="stMetric"] {{ background: var(--sra-surface); }}
[data-testid="stMetricLabel"] p {{ font-size: 0.8125rem; font-weight: 500; color: var(--sra-text-2); }}
[data-testid="stMetricValue"] {{ font-weight: 650; letter-spacing: -0.02em; }}

/* bordered containers with key card_* read as cards on the tinted page */
[class*="st-key-card_"] {{ background: var(--sra-surface); border-radius: 0.875rem !important;
                          padding: 1.25rem 1.25rem 1rem !important; }}
/* cards side by side get the same height */
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child,
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:only-child > [class*="st-key-card_"] {{ height: 100%; }}

/* insight callout */
.sra-insight {{ display: flex; gap: 0.625rem; align-items: flex-start; margin-top: 0.5rem;
               padding: 0.75rem 0.875rem; border-radius: 0.625rem; background: var(--sra-primary-soft);
               color: var(--sra-text); font-size: 0.9rem; line-height: 1.45; }}
.sra-insight b {{ color: var(--sra-primary); font-weight: 600; white-space: nowrap; }}

/* risk card */
.sra-risk {{ border-radius: 0.75rem; padding: 1rem 1.125rem; border: 1px solid var(--line);
            background: var(--bg); color: var(--fg); }}
.sra-risk-head {{ display: flex; align-items: center; gap: 0.5rem; font-weight: 650; font-size: 1.0625rem; }}
.sra-risk-icon {{ width: 1.5rem; height: 1.5rem; flex: none; }}
.sra-risk-score {{ display: flex; justify-content: space-between; align-items: baseline; margin-top: 0.875rem;
                  font-size: 0.8125rem; color: var(--sra-text-2); }}
.sra-risk-score strong {{ font-size: 1.5rem; color: var(--fg); font-variant-numeric: tabular-nums; }}
.sra-meter {{ position: relative; height: 8px; border-radius: 999px; background: var(--sra-surface-alt);
             margin: 0.375rem 0 0.25rem; overflow: visible; }}
.sra-meter-fill {{ position: absolute; inset: 0 auto 0 0; border-radius: 999px; background: var(--line); }}
.sra-meter-mark {{ position: absolute; top: -4px; width: 2px; height: 16px; background: var(--sra-text-2); }}
.sra-meter-legend {{ font-size: 0.75rem; color: var(--sra-text-3); text-align: right; }}
.sra-risk-safe {{ margin-top: 0.75rem; font-size: 0.9375rem; color: var(--sra-text); }}
.sra-foot {{ font-size: 0.8125rem; color: var(--sra-text-3); margin-top: 0.5rem; line-height: 1.45; }}

/* compact risk line under the slider – only when the risk card is stacked below (see media query) */
.sra-inline-risk {{ display: none; align-items: center; gap: 0.5rem; margin: -0.25rem 0 0.75rem;
                   padding: 0.625rem 0.75rem; border-radius: 0.625rem; border: 1px solid var(--line);
                   background: var(--bg); color: var(--fg); font-size: 0.9375rem; }}
.sra-inline-risk .sra-risk-icon {{ width: 1.25rem; height: 1.25rem; }}
.sra-inline-risk span {{ margin-left: auto; font-variant-numeric: tabular-nums; }}

/* empty state */
.sra-empty {{ border: 1px dashed var(--sra-border); border-radius: 0.75rem; padding: 1.5rem;
             text-align: center; color: var(--sra-text-3); font-size: 0.9375rem; }}

/* footer: connection status + data source */
.sra-footer {{ display: flex; flex-wrap: wrap; gap: 0.5rem 1.5rem; margin-top: 2.5rem; padding-top: 1rem;
              border-top: 1px solid var(--sra-border); font-size: 0.8125rem; color: var(--sra-text-3); }}
.sra-status {{ display: inline-flex; align-items: center; gap: 0.375rem; }}
.sra-dot {{ width: 0.5rem; height: 0.5rem; border-radius: 50%; background: var(--sra-primary); }}
.st-key-lang_switch {{ align-items: flex-end; }}

/* ---------- TABLET FIRST: reps use it on a tablet, on the road ---------- */
/* touch targets at least 44 × 44 px (WCAG 2.5.5, Apple HIG) */
.stButton button, [data-testid="stButtonGroup"] button, [data-testid="stPageLink"] a,
[data-testid="stExpander"] summary {{ min-height: 44px; }}
[data-testid="stTooltipHoverTarget"] {{ min-width: 24px; min-height: 24px; justify-content: center; }}
[data-testid="stButtonGroup"] button {{ min-width: 44px; padding-inline: 0.875rem; }}
[data-baseweb="select"] > div, [data-testid="stNumberInputContainer"], [data-testid="stDateInputField"],
[data-baseweb="input"] {{ min-height: 44px; }}
[data-testid="stSlider"] [role="slider"] {{ width: 1.5rem; height: 1.5rem; }}
[data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"] {{ min-width: 40px; }}

/* tablet portrait and narrower: two-column rows stack, KPI tiles go 2 × 2 */
@media (max-width: 1000px) {{
  .block-container {{ padding-left: 1.25rem; padding-right: 1.25rem; padding-top: 4.5rem; }}
  [class*="st-key-row_stack"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap; }}
  [class*="st-key-row_stack"] > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{ min-width: 100%; }}
  .st-key-row_kpis > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"],
  .st-key-row_filters > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap; }}
  .st-key-row_kpis > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  .st-key-row_filters > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{ min-width: calc(50% - 0.5rem); }}
  .sra-title {{ font-size: 1.75rem; }}
  .sra-inline-risk {{ display: flex; }}
}}
</style>
""", unsafe_allow_html=True)


ICONS = {
    "warn": """<svg class="sra-risk-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3.5 2.8 19.5h18.4L12 3.5Z" fill="currentColor" opacity=".14"/><path d="M12 3.5 2.8 19.5h18.4L12 3.5Z" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M12 9.5v4.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="16.8" r="1.1" fill="currentColor"/></svg>""",
    "ok": """<svg class="sra-risk-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9.2" fill="currentColor" opacity=".14"/><circle cx="12" cy="12" r="9.2" stroke="currentColor" stroke-width="1.8"/><path d="m7.8 12.3 2.8 2.8 5.6-5.8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>""",
}
