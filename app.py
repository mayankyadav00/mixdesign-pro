"""MixDesign Pro — Streamlit Application Entrypoint."""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="MixDesign Pro | IS 10262 Concrete Engineering",
    page_icon="🧱",
    layout="wide",
    initial_sidebar_state="expanded",
)

from components.session import ensure_session_state
from components.theme import apply_theme, status_badge_html
from pages import (
    comparison,
    dashboard,
    engineering_reference,
    material_library,
    new_mix,
    optimisation,
    project_history,
    results,
    sensitivity,
)

PAGES = {
    "Dashboard": dashboard.render,
    "New Mix Design": new_mix.render,
    "Results": results.render,
    "Mix Comparison": comparison.render,
    "Optimisation Studio": optimisation.render,
    "Sensitivity Analysis": sensitivity.render,
    "Material Library": material_library.render,
    "Project History": project_history.render,
    "Engineering Reference": engineering_reference.render,
}


def main() -> None:
    ensure_session_state()
    theme = apply_theme(st.session_state.theme)
    _ = theme

    with st.sidebar:
        st.markdown(
            """
            <div style="padding-bottom:0.5rem;">
                <div style="font-size:1.18rem; font-weight:700; letter-spacing:-0.02em;">MixDesign Pro</div>
                <div style="font-size:0.78rem; opacity:0.75;">IS 10262:2019 &amp; IS 456:2000 Engine</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Navigation
        nav_options = list(PAGES.keys())
        cur_idx = nav_options.index(st.session_state.current_page) if st.session_state.current_page in nav_options else 0
        chosen_page = st.radio("Navigation", nav_options, index=cur_idx, label_visibility="collapsed")
        if chosen_page != st.session_state.current_page:
            st.session_state.current_page = chosen_page
            st.rerun()

        st.divider()
        active = st.session_state.active_result
        st.caption("Active Trial Mix")
        st.markdown(
            f"**{active.inputs.mix_name}**  \n"
            f"`{active.inputs.grade}` · `w/cm {active.final_w_cm:.3f}`  \n"
            + (status_badge_html(active.durability.overall_status) if active.durability else ""),
            unsafe_allow_html=True,
        )

        st.divider()
        dark_on = st.toggle("Dark Theme", value=(st.session_state.theme == "dark"))
        desired_theme = "dark" if dark_on else "light"
        if desired_theme != st.session_state.theme:
            st.session_state.theme = desired_theme
            st.rerun()

        st.caption(
            "Theoretical trial mix calculator only. Field proportions require 3-4 laboratory trial batches per IS 10262:2019."
        )

    render_fn = PAGES.get(st.session_state.current_page, dashboard.render)
    render_fn()


if __name__ == "__main__":
    main()
