"""Minimalist engineering SaaS theme styles (Light & Dark) and status badges."""

from __future__ import annotations

import streamlit as st


def get_theme_palette(theme: str = "light") -> dict[str, str]:
    """Return consistent semantic colors for CSS and Plotly charts."""
    if theme == "dark":
        return {
            "bg": "#0B1120",
            "surface": "#111827",
            "surface_alt": "#1E293B",
            "border": "#334155",
            "text": "#F1F5F9",
            "text_muted": "#94A3B8",
            "accent": "#14B8A6",
            "accent_soft": "rgba(20, 184, 166, 0.16)",
            "pass_bg": "rgba(22, 163, 74, 0.20)",
            "pass_fg": "#4ADE80",
            "fail_bg": "rgba(220, 38, 38, 0.20)",
            "fail_fg": "#F87171",
            "warn_bg": "rgba(217, 119, 6, 0.20)",
            "warn_fg": "#FBBF24",
            "plotly_template": "plotly_dark",
            "grid": "#1F2937",
            "code_bg": "#1E293B",
            "code_fg": "#5EEAD4",
        }
    return {
        "bg": "#F8FAFC",
        "surface": "#FFFFFF",
        "surface_alt": "#F1F5F9",
        "border": "#CBD5E1",
        "text": "#0F172A",
        "text_muted": "#475569",
        "accent": "#0F766E",
        "accent_soft": "rgba(15, 118, 110, 0.10)",
        "pass_bg": "#DCFCE7",
        "pass_fg": "#166534",
        "fail_bg": "#FEE2E2",
        "fail_fg": "#991B1B",
        "warn_bg": "#FEF3C7",
        "warn_fg": "#92400E",
        "plotly_template": "plotly_white",
        "grid": "#E2E8F0",
        "code_bg": "#F1F5F9",
        "code_fg": "#0F766E",
    }


def apply_theme(theme: str = "light") -> dict[str, str]:
    """Inject crisp Light/Dark engineering CSS into Streamlit."""
    p = get_theme_palette(theme)
    st.markdown(
        f"""
        <style>
        :root {{
            --mdp-bg: {p['bg']};
            --mdp-surface: {p['surface']};
            --mdp-surface-alt: {p['surface_alt']};
            --mdp-border: {p['border']};
            --mdp-text: {p['text']};
            --mdp-muted: {p['text_muted']};
            --mdp-accent: {p['accent']};
            --background-color: {p['bg']};
            --secondary-background-color: {p['surface']};
            --text-color: {p['text']};
            --primary-color: {p['accent']};
        }}
        [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"], [role="option"] {{
            background-color: {p['surface']} !important;
            color: {p['text']} !important;
        }}
        [role="option"]:hover {{
            background-color: {p['surface_alt']} !important;
        }}
        .stApp, [data-testid="stAppViewContainer"] {{
            background-color: {p['bg']};
            color: {p['text']};
            font-family: 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
        }}
        [data-testid="stHeader"] {{
            background-color: {p['bg']};
            color: {p['text']};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {p['surface']};
            border-right: 1px solid {p['border']};
        }}
        section[data-testid="stSidebar"] *,
        .stApp p, .stApp li, .stApp span, .stApp label,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stCaptionContainer"] p {{
            color: {p['text']};
        }}
        .stApp code {{
            background-color: {p['code_bg']};
            color: {p['code_fg']};
            padding: 0.12rem 0.35rem;
            border-radius: 4px;
            border: 1px solid {p['border']};
            font-size: 0.85em;
        }}
        .main .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1320px;
        }}
        h1, h2, h3, h4, h5 {{
            color: {p['text']};
            font-weight: 600;
            letter-spacing: -0.015em;
        }}
        /* Buttons (primary, secondary, download) */
        div.stButton > button[kind="primary"] {{
            background-color: {p['accent']};
            border: 1px solid {p['accent']};
            color: #FFFFFF !important;
        }}
        div.stButton > button[kind="primary"] * {{
            color: #FFFFFF !important;
        }}
        div.stButton > button[kind="secondary"],
        div.stDownloadButton > button {{
            background-color: {p['surface']};
            border: 1px solid {p['border']};
            color: {p['text']} !important;
        }}
        div.stButton > button[kind="secondary"] *,
        div.stDownloadButton > button * {{
            color: {p['text']} !important;
        }}
        div.stButton > button[kind="secondary"]:hover,
        div.stDownloadButton > button:hover {{
            border-color: {p['accent']};
            background-color: {p['surface_alt']};
        }}
        /* Inputs, Selectboxes, Tabs & Expanders */
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div,
        .stNumberInput input,
        .stTextInput input {{
            background-color: {p['surface']} !important;
            color: {p['text']} !important;
            border-color: {p['border']} !important;
        }}
        button[data-baseweb="tab"] {{
            color: {p['text_muted']} !important;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {p['accent']} !important;
            border-bottom-color: {p['accent']} !important;
            font-weight: 600;
        }}
        [data-testid="stExpander"] {{
            background-color: {p['surface']};
            border: 1px solid {p['border']};
            border-radius: 6px;
        }}
        [data-testid="stAlert"],
        [data-testid="stAlert"] > div {{
            background-color: {p['surface_alt']} !important;
            color: {p['text']} !important;
            border-color: {p['border']} !important;
        }}
        [data-testid="stAlert"] * {{
            color: {p['text']} !important;
        }}
        [data-testid="stDataFrame"] {{
            border: 1px solid {p['border']};
            border-radius: 6px;
        }}
        .mdp-page-header {{
            border-bottom: 1px solid {p['border']};
            padding-bottom: 0.75rem;
            margin-bottom: 1.25rem;
        }}
        .mdp-page-subtitle {{
            color: {p['text_muted']} !important;
            font-size: 0.92rem;
            margin-top: 0.25rem;
        }}
        .mdp-kpi {{
            background-color: {p['surface']};
            border: 1px solid {p['border']};
            border-radius: 6px;
            padding: 0.85rem 1rem;
            min-height: 108px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            transition: border-color 0.15s ease;
        }}
        .mdp-kpi:hover {{
            border-color: {p['accent']};
        }}
        .mdp-kpi-label {{
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: {p['text_muted']} !important;
            font-weight: 600;
        }}
        .mdp-kpi-value {{
            font-size: 1.32rem;
            font-weight: 600;
            color: {p['text']} !important;
            font-variant-numeric: tabular-nums;
            margin-top: 0.2rem;
            white-space: nowrap;
        }}
        .mdp-kpi-sub {{
            font-size: 0.76rem;
            color: {p['text_muted']} !important;
            margin-top: 0.15rem;
        }}
        .mdp-badge {{
            display: inline-block;
            padding: 0.18rem 0.55rem;
            border-radius: 4px;
            font-size: 0.76rem;
            font-weight: 600;
            letter-spacing: 0.02em;
        }}
        .mdp-badge-pass {{ background: {p['pass_bg']}; color: {p['pass_fg']} !important; }}
        .mdp-badge-fail {{ background: {p['fail_bg']}; color: {p['fail_fg']} !important; }}
        .mdp-badge-verify {{ background: {p['warn_bg']}; color: {p['warn_fg']} !important; }}
        .mdp-badge-neutral {{ background: {p['accent_soft']}; color: {p['accent']} !important; }}
        .mdp-step-box {{
            background: {p['surface']};
            border: 1px solid {p['border']};
            border-left: 3px solid {p['accent']};
            border-radius: 5px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.65rem;
        }}
        .mdp-mono {{
            font-family: 'JetBrains Mono', 'Consolas', monospace;
            font-size: 0.85rem;
            color: {p['text']};
        }}
        .mdp-wizard-track {{
            display: flex;
            gap: 0.5rem;
            margin-bottom: 1.1rem;
            flex-wrap: wrap;
        }}
        .mdp-wizard-step {{
            flex: 1;
            min-width: 140px;
            padding: 0.5rem 0.75rem;
            border: 1px solid {p['border']};
            border-radius: 5px;
            background: {p['surface']};
            font-size: 0.82rem;
            color: {p['text_muted']} !important;
        }}
        .mdp-wizard-step.active {{
            border-color: {p['accent']};
            background: {p['accent_soft']};
            color: {p['text']} !important;
            font-weight: 600;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return p


def render_page_header(title: str, subtitle: str) -> None:
    """Render standardized page header."""
    st.markdown(
        f"""
        <div class="mdp-page-header">
            <h2 style="margin:0;">{title}</h2>
            <div class="mdp-page-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi(label: str, value: str, sub: str = "") -> None:
    """Render a clean tabular KPI tile."""
    sub_html = f'<div class="mdp-kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="mdp-kpi">
            <div class="mdp-kpi-label">{label}</div>
            <div class="mdp-kpi-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge_html(status: str) -> str:
    """Return HTML badge for Pass / Fail / Verification Required."""
    norm = status.strip().lower()
    if norm == "pass":
        cls = "mdp-badge-pass"
    elif norm == "fail":
        cls = "mdp-badge-fail"
    elif "verif" in norm:
        cls = "mdp-badge-verify"
    else:
        cls = "mdp-badge-neutral"
    return f'<span class="mdp-badge {cls}">{status}</span>'
