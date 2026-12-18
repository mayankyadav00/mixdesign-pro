"""Interactive engineering sensitivity analysis across 6 key parameters."""

from __future__ import annotations

import numpy as np
import streamlit as st

from components.charts import chart_sensitivity_lines
from components.theme import render_page_header
from engine.sensitivity import run_sensitivity_sweep

PARAM_META = {
    "w_c_ratio": ("Water-Binder Ratio (Manual w/c)", 0.28, 0.60, 12),
    "slump_mm": ("Required Workability Slump (mm)", 25.0, 175.0, 11),
    "cement_price": ("Cement Unit Price (INR/kg)", 4.0, 14.0, 11),
    "fly_ash_pct": ("Fly Ash Replacement (%)", 0.0, 45.0, 10),
    "ggbs_pct": ("GGBS Replacement (%)", 0.0, 65.0, 14),
    "admixture_water_reduction_pct": ("Admixture Water Reduction (%)", 0.0, 35.0, 11),
}


def render() -> None:
    render_page_header(
        "Parametric Sensitivity Analysis",
        "Quantify how changes in w/c, slump, cement cost, SCM replacement, and admixture efficiency shift quantities, cost, and carbon.",
    )
    theme = st.session_state.theme
    base = st.session_state.draft_input

    param = st.selectbox(
        "Select Parameter to Sweep",
        list(PARAM_META.keys()),
        format_func=lambda k: PARAM_META[k][0],
    )
    label, default_min, default_max, default_pts = PARAM_META[param]

    c1, c2, c3 = st.columns(3)
    with c1:
        p_min = st.number_input("Minimum Value", value=float(default_min), step=0.5 if default_max > 1 else 0.02)
    with c2:
        p_max = st.number_input("Maximum Value", value=float(default_max), step=0.5 if default_max > 1 else 0.02)
    with c3:
        n_pts = st.slider("Evaluation Points", 5, 25, int(default_pts))

    if p_max <= p_min:
        st.error("Maximum value must exceed minimum value.")
        return

    values = np.round(np.linspace(p_min, p_max, n_pts), 4)
    df = run_sensitivity_sweep(base, param, values)
    if df.empty:
        st.warning("No valid mix points generated across this parameter range.")
        return

    fig1, fig2 = chart_sensitivity_lines(df, label, theme=theme)
    col_a, col_b = st.columns(2)
    with col_a:
        st.plotly_chart(fig1, use_container_width=True)
    with col_b:
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Sweep Data Table")
    st.dataframe(df, use_container_width=True, hide_index=True)
