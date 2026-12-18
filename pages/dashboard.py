"""Dashboard overview page showing saved projects, cost/carbon KPIs, and quick actions."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.session import get_workspace_session_id, seed_benchmark_mixes_if_requested, set_active_mix
from components.theme import render_kpi, render_page_header, status_badge_html
from database.db import get_mix, input_from_saved_row, list_comparisons, list_mixes


def render() -> None:
    render_page_header(
        "Engineering Dashboard",
        "Overview of saved concrete trial mixes, compliance summary, cost/carbon metrics, and quick navigation.",
    )

    sid = get_workspace_session_id()
    mixes = list_mixes(session_id=sid)
    comparisons = list_comparisons(session_id=sid)

    total_saved = len(mixes)
    avg_cost = (
        sum(float(m["total_cost_inr"]) for m in mixes) / total_saved if total_saved else 0.0
    )
    avg_carbon = (
        sum(float(m["total_carbon_kgco2e"]) for m in mixes) / total_saved if total_saved else 0.0
    )
    compliant_count = sum(1 for m in mixes if m["compliance_status"] == "Pass")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi("Saved Mix Designs", f"{total_saved}", "Stored locally in SQLite")
    with c2:
        render_kpi("Average Material Cost", f"₹{avg_cost:,.0f}/m³" if total_saved else "—", "Illustrative material rates")
    with c3:
        render_kpi("Average Embodied Carbon", f"{avg_carbon:,.1f} kgCO₂e/m³" if total_saved else "—", "Cradle-to-gate binder + agg")
    with c4:
        render_kpi("Pass Durability Checks", f"{compliant_count}/{total_saved}" if total_saved else "0/0", "IS 456:2000 & IS 10262:2019")

    st.markdown("")
    q1, q2, q3 = st.columns([1.2, 1.2, 1.6])
    with q1:
        if st.button("+ Start New Mix Design", type="primary", use_container_width=True):
            st.session_state.wizard_step = 1
            st.session_state.current_page = "New Mix Design"
            st.rerun()
    with q2:
        if st.button("Open Optimisation Studio", use_container_width=True):
            st.session_state.current_page = "Optimisation Studio"
            st.rerun()
    with q3:
        if st.button("Calculate & Save BIS Annex Benchmarks (A–F)", use_container_width=True):
            added = seed_benchmark_mixes_if_requested()
            if added > 0:
                st.success(f"Calculated via IS 10262 engine and saved {added} BIS benchmark trial mixes.")
                st.rerun()
            else:
                st.info("All 6 BIS benchmark mixes are already present in Project History.")

    st.divider()
    left, right = st.columns([1.6, 1.0])

    with left:
        st.subheader("Recent Saved Trial Mixes")
        if not mixes:
            st.info(
                "No saved trial mixes in the database yet. Start a **New Mix Design** or click **Calculate & Save BIS Annex Benchmarks** above to populate reference cases."
            )
        else:
            recent = mixes[:8]
            df = pd.DataFrame(
                [
                    {
                        "Project": r["project_name"],
                        "Mix Name": r["mix_name"],
                        "Grade": r["grade"],
                        "Exposure": r["exposure"],
                        "Method": r["methodology"],
                        "Cost (INR/m³)": round(float(r["total_cost_inr"]), 1),
                        "Carbon (kgCO₂e/m³)": round(float(r["total_carbon_kgco2e"]), 1),
                        "Status": r["compliance_status"],
                        "Updated": r["updated_at"],
                    }
                    for r in recent
                ]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)

            sel_col, btn_col = st.columns([2, 1])
            with sel_col:
                labels = {f"{r['mix_name']} ({r['grade']} — {r['project_name']})": r["id"] for r in recent}
                chosen_label = st.selectbox("Quick Open Saved Mix", list(labels.keys()), key="dash_open_mix")
            with btn_col:
                st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
                if st.button("Inspect in Results", use_container_width=True):
                    row = get_mix(labels[chosen_label], session_id=sid)
                    if row:
                        inp = input_from_saved_row(row)
                        set_active_mix(inp)
                        st.session_state.current_page = "Results"
                        st.rerun()

    with right:
        st.subheader("Active Mix Snapshot")
        active = st.session_state.active_result
        st.markdown(
            f"**{active.inputs.mix_name}** · `{active.inputs.grade}` · `{active.inputs.exposure}`  \n"
            + (status_badge_html(active.durability.overall_status) if active.durability else ""),
            unsafe_allow_html=True,
        )
        st.write(
            f"- **Target Strength:** {active.target_mean_strength_mpa:.2f} MPa\n"
            f"- **Adopted w/cm:** {active.final_w_cm:.3f}\n"
            f"- **Mix Ratio:** `{active.mix_ratio_by_mass}`\n"
            f"- **Cost / Carbon:** ₹{active.total_cost_inr_per_m3:,.1f}/m³ | {active.total_carbon_kgco2e_per_m3:,.1f} kgCO₂e/m³"
        )
        if st.button("View Active Calculation Sheet", use_container_width=True):
            st.session_state.current_page = "Results"
            st.rerun()

        st.subheader("Recent Comparisons")
        if not comparisons:
            st.caption("No comparison snapshots saved yet. Visit **Mix Comparison** to compare 4+ mixes.")
        else:
            for cmp_row in comparisons[:4]:
                st.markdown(
                    f"- **{cmp_row['title']}** ({cmp_row['created_at']})"
                )
