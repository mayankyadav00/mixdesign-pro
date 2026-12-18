"""Multi-mix side-by-side comparison page (4+ mixes, savings %, charts, durability)."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd
import streamlit as st

from components.charts import chart_comparison_bars
from components.session import get_workspace_session_id
from components.theme import render_page_header
from database.db import get_mix, input_from_saved_row, list_mixes, save_comparison
from engine import MixDesignInput, MixDesignResult, calculate_mix_design
from reports import generate_csv_bytes, generate_excel_bytes


def _default_comparison_mixes(base: MixDesignInput) -> list[MixDesignResult]:
    """Generate 4 genuine live-calculated trial mix variants from base inputs when DB has < 4 mixes."""
    variants = [
        ("OPC Baseline (0% SCM)", 0.0, 0.0, 0.0),
        ("Fly Ash 25% (+10% Binder)", 25.0, 0.0, 10.0),
        ("GGBS 40% Blend", 0.0, 40.0, 0.0),
        ("Ternary 20% FA + 25% GGBS", 20.0, 25.0, 5.0),
    ]
    out: list[MixDesignResult] = []
    for name, fa, ggbs, inc in variants:
        inp = replace(
            base,
            mix_name=name,
            fly_ash_pct=fa,
            ggbs_pct=ggbs,
            silica_fume_pct=0.0,
            cementitious_increase_pct=inc,
        )
        res = calculate_mix_design(inp)
        if res.is_valid:
            out.append(res)
    return out


def render() -> None:
    render_page_header(
        "Concrete Mix Comparison",
        "Simultaneous multi-mix evaluation (4+ mixes) comparing material quantities, cost, embodied carbon, and durability compliance.",
    )
    theme = st.session_state.theme
    sid = get_workspace_session_id()
    saved = list_mixes(session_id=sid)

    source_mode = st.radio(
        "Comparison Source",
        ["Saved Mixes from SQLite DB", "Live Variant Comparison from Active Mix (OPC vs FA vs GGBS vs Ternary)"],
        horizontal=True,
        index=0 if len(saved) >= 4 else 1,
    )

    selected_results: list[MixDesignResult] = []
    selected_ids: list[str] = []

    if source_mode == "Saved Mixes from SQLite DB":
        if len(saved) < 2:
            st.warning("Save at least 2 (recommended 4+) mixes in Project History or switch to Live Variant Comparison.")
            return
        label_to_id = {f"{r['mix_name']} ({r['grade']} — {r['project_name']})": r["id"] for r in saved}
        default_labels = list(label_to_id.keys())[: min(4, len(label_to_id))]
        chosen = st.multiselect(
            "Select 4 or more Mix Designs to Compare",
            list(label_to_id.keys()),
            default=default_labels,
        )
        for lbl in chosen:
            mid = label_to_id[lbl]
            row = get_mix(mid, session_id=sid)
            if row:
                inp = input_from_saved_row(row)
                res = calculate_mix_design(inp)
                if res.is_valid:
                    selected_results.append(res)
                    selected_ids.append(mid)
    else:
        selected_results = _default_comparison_mixes(st.session_state.draft_input)

    if len(selected_results) < 2:
        st.info("Select at least 2 valid mixes to populate comparison charts and savings calculations.")
        return

    baseline_names = [f"{r.inputs.mix_name} ({r.inputs.grade})" for r in selected_results]
    base_idx = st.selectbox("Select Reference Baseline for % Savings", range(len(selected_results)), format_func=lambda i: baseline_names[i])
    base_res = selected_results[base_idx]

    # Build comparison dataframe
    comp_rows = []
    for r in selected_results:
        cost_sav = ((base_res.total_cost_inr_per_m3 - r.total_cost_inr_per_m3) / base_res.total_cost_inr_per_m3 * 100.0) if base_res.total_cost_inr_per_m3 else 0.0
        carb_sav = ((base_res.total_carbon_kgco2e_per_m3 - r.total_carbon_kgco2e_per_m3) / base_res.total_carbon_kgco2e_per_m3 * 100.0) if base_res.total_carbon_kgco2e_per_m3 else 0.0
        cem_sav = ((base_res.cement_kg_m3 - r.cement_kg_m3) / base_res.cement_kg_m3 * 100.0) if base_res.cement_kg_m3 else 0.0
        comp_rows.append(
            {
                "Mix Name": r.inputs.mix_name,
                "Grade": r.inputs.grade,
                "Exposure": r.inputs.exposure,
                "w/cm": round(r.final_w_cm, 3),
                "Cement (kg/m³)": round(r.cement_kg_m3, 1),
                "Fly Ash (kg/m³)": round(r.fly_ash_kg_m3, 1),
                "GGBS (kg/m³)": round(r.ggbs_kg_m3, 1),
                "Total Binder (kg/m³)": round(r.total_cementitious_kg_m3, 1),
                "Water SSD (kg/m³)": round(r.water_net_ssd_kg_m3, 1),
                "FA SSD (kg/m³)": round(r.fine_aggregate_ssd_kg_m3, 1),
                "CA SSD (kg/m³)": round(r.coarse_aggregate_ssd_kg_m3, 1),
                "Admixture (kg/m³)": round(r.admixture_kg_m3, 2),
                "Cost (INR/m³)": round(r.total_cost_inr_per_m3, 1),
                "Cost Savings (%)": round(cost_sav, 1),
                "Carbon (kgCO₂e/m³)": round(r.total_carbon_kgco2e_per_m3, 1),
                "Carbon Savings (%)": round(carb_sav, 1),
                "Cement Savings (%)": round(cem_sav, 1),
                "Durability Status": r.durability.overall_status if r.durability else "Fail",
                "Code Limits": r.code_compliance_status,
                "Material Suitability": r.material_suitability_status,
                "Lab Validation": "Required (Trials 1-4)",
            }
        )

    st.subheader("Side-by-Side Proportions, Savings & Compliance")
    st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.plotly_chart(chart_comparison_bars(selected_results, "cost", theme=theme), use_container_width=True)
    with c2:
        st.plotly_chart(chart_comparison_bars(selected_results, "carbon", theme=theme), use_container_width=True)
    with c3:
        st.plotly_chart(chart_comparison_bars(selected_results, "cement", theme=theme), use_container_width=True)

    st.divider()
    ex1, ex2, ex3 = st.columns(3)
    with ex1:
        cmp_title = st.text_input("Snapshot Title", value=f"{base_res.inputs.grade} Binder Comparison")
        if st.button("Save Comparison Snapshot", use_container_width=True):
            save_comparison(cmp_title, selected_ids, {"rows": comp_rows}, session_id=sid)
            st.success("Comparison snapshot saved to SQLite.")
    with ex2:
        st.download_button(
            "Export Comparison Excel (.xlsx)",
            data=generate_excel_bytes(base_res, comparison_results=selected_results),
            file_name="Mix_Comparison.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with ex3:
        st.download_button(
            "Export Comparison CSV",
            data=generate_csv_bytes(selected_results),
            file_name="Mix_Comparison.csv",
            mime="text/csv",
            use_container_width=True,
        )
