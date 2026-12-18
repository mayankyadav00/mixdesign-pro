"""Detailed calculation results, durability compliance, charts, step sheet, and exports."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.charts import chart_mass_distribution, chart_volume_distribution
from components.session import get_workspace_session_id
from components.theme import render_kpi, render_page_header, status_badge_html
from database.db import save_mix
from engine.models import MixDesignResult
from reports import generate_csv_bytes, generate_excel_bytes, generate_mix_pdf_bytes


def render() -> None:
    res: MixDesignResult = st.session_state.active_result
    theme = st.session_state.theme

    render_page_header(
        f"Mix Design Results — {res.inputs.mix_name}",
        f"Project: {res.inputs.project_name} | Methodology: {res.inputs.methodology} | Grade: {res.inputs.grade} | Exposure: {res.inputs.exposure}",
    )

    if not res.is_valid:
        st.error("Mix design calculation failed validation:")
        for e in res.validation_errors:
            st.error(e)
        return

    st.warning(res.disclaimer)

    for w in res.verification_flags:
        st.info(f"Verification Flag: {w}")

    # KPI Row
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi("Target Mean Strength", f"{res.target_mean_strength_mpa:.2f} MPa", f"f_ck={res.f_ck_mpa:.0f}, S={res.std_dev_s_mpa:.2f}")
    with k2:
        render_kpi("Adopted Free w/cm", f"{res.final_w_cm:.3f}", f"Durability max: {res.durability_max_w_c:.2f}")
    with k3:
        render_kpi("Mix Ratio (By Mass)", res.mix_ratio_by_mass, f"Binder {res.total_cementitious_kg_m3:.1f} kg/m³")
    with k4:
        render_kpi("Material Cost", f"₹{res.total_cost_inr_per_m3:,.1f}/m³", "Illustrative default rates (editable)")
    with k5:
        render_kpi("Embodied Carbon", f"{res.total_carbon_kgco2e_per_m3:,.1f} kgCO₂e", f"Illustrative EPD | {res.binder_carbon_intensity:.3f}/kg binder")

    st.markdown("")
    act1, act2, act3, act4 = st.columns(4)
    with act1:
        if st.button("Save Mix to SQLite DB", use_container_width=True, type="primary"):
            new_id = save_mix(res, session_id=get_workspace_session_id())
            st.success(f"Saved trial mix to isolated session workspace (ID: {new_id[:8]}...).")
    with act2:
        st.download_button(
            "Download PDF Report",
            data=generate_mix_pdf_bytes(res),
            file_name=f"{res.inputs.mix_name.replace(' ', '_')}_Report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with act3:
        st.download_button(
            "Download Excel Workbook",
            data=generate_excel_bytes(res),
            file_name=f"{res.inputs.mix_name.replace(' ', '_')}_Workbook.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with act4:
        st.download_button(
            "Download CSV",
            data=generate_csv_bytes([res]),
            file_name=f"{res.inputs.mix_name.replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.divider()
    st.subheader("1. Batching Quantities per 1 m³ of Concrete (SSD vs. Field-Adjusted)")
    qty_df = pd.DataFrame(
        [
            ("Cement (OPC / Blended)", res.cement_kg_m3, res.cement_kg_m3, res.volumes_m3.get("Cement", 0.0), res.cost_breakdown_inr.get("Cement", 0.0), res.carbon_breakdown_kgco2e.get("Cement", 0.0)),
            ("Fly Ash (IS 3812 Part 1)", res.fly_ash_kg_m3, res.fly_ash_kg_m3, res.volumes_m3.get("Fly Ash", 0.0), res.cost_breakdown_inr.get("Fly Ash", 0.0), res.carbon_breakdown_kgco2e.get("Fly Ash", 0.0)),
            ("GGBS (IS 16714)", res.ggbs_kg_m3, res.ggbs_kg_m3, res.volumes_m3.get("GGBS", 0.0), res.cost_breakdown_inr.get("GGBS", 0.0), res.carbon_breakdown_kgco2e.get("GGBS", 0.0)),
            ("Silica Fume (IS 15388)", res.silica_fume_kg_m3, res.silica_fume_kg_m3, res.volumes_m3.get("Silica Fume", 0.0), res.cost_breakdown_inr.get("Silica Fume", 0.0), res.carbon_breakdown_kgco2e.get("Silica Fume", 0.0)),
            ("Water (Net Mixing Paste)", res.water_net_ssd_kg_m3, res.water_to_add_site_kg_m3, res.volumes_m3.get("Water", 0.0), res.cost_breakdown_inr.get("Water", 0.0), res.carbon_breakdown_kgco2e.get("Water", 0.0)),
            (f"Fine Aggregate ({res.fa_moisture_state})", res.fine_aggregate_ssd_kg_m3, res.fine_aggregate_site_kg_m3, res.volumes_m3.get("Fine Aggregate", 0.0), res.cost_breakdown_inr.get("Fine Aggregate", 0.0), res.carbon_breakdown_kgco2e.get("Fine Aggregate", 0.0)),
            (f"Coarse Aggregate ({res.ca_moisture_state})", res.coarse_aggregate_ssd_kg_m3, res.coarse_aggregate_site_kg_m3, res.volumes_m3.get("Coarse Aggregate", 0.0), res.cost_breakdown_inr.get("Coarse Aggregate", 0.0), res.carbon_breakdown_kgco2e.get("Coarse Aggregate", 0.0)),
            ("Chemical Admixture", res.admixture_kg_m3, res.admixture_kg_m3, res.volumes_m3.get("Chemical Admixture", 0.0), res.cost_breakdown_inr.get("Chemical Admixture", 0.0), res.carbon_breakdown_kgco2e.get("Chemical Admixture", 0.0)),
            ("Entrapped Air", 0.0, 0.0, res.volumes_m3.get("Entrapped Air", 0.0), 0.0, 0.0),
        ],
        columns=["Material", "SSD Mass (kg/m³)", "Site-Adjusted Mass (kg/m³)", "Absolute Volume (m³)", "Cost (INR/m³)", "Carbon (kgCO₂e/m³)"],
    )
    st.dataframe(qty_df, use_container_width=True, hide_index=True)
    adm_w_note = (
        f" | Admixture Water Deducted = {res.admixture_water_kg_m3:.2f} kg/m³ -> SSD Added Water = {res.batching_water_ssd_kg_m3:.2f} kg/m³"
        if res.admixture_water_kg_m3 > 0
        else ""
    )
    st.caption(
        f"Volume Balance Verification: Sum of Volumes = {res.total_volume_m3:.4f} m³ (balance error = {res.volume_balance_error_m3:+.5f} m³) | Fresh SSD Density = {res.fresh_density_ssd_kg_m3:,.1f} kg/m³{adm_w_note}"
    )

    ch1, ch2 = st.columns(2)
    with ch1:
        st.plotly_chart(chart_mass_distribution(res, theme=theme), use_container_width=True)
    with ch2:
        st.plotly_chart(chart_volume_distribution(res, theme=theme), use_container_width=True)

    st.divider()
    st.subheader("2. Code-Based Durability, Suitability & Validation Status")
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown(f"**Mathematical Validity:**<br>{status_badge_html('Pass' if res.mathematical_validity_status == 'Valid' else 'Fail')}", unsafe_allow_html=True)
    with s2:
        st.markdown(f"**Code-Limit Checks:**<br>{status_badge_html(res.code_compliance_status)}", unsafe_allow_html=True)
    with s3:
        st.markdown(f"**Material Suitability:**<br>{status_badge_html(res.material_suitability_status)}", unsafe_allow_html=True)
    with s4:
        st.markdown(f"**Lab Strength Validation:**<br>{status_badge_html('Verification Required')}", unsafe_allow_html=True)
    st.caption(res.lab_validation_status)

    if res.durability:
        st.markdown(
            f"Overall Combined Assessment: {status_badge_html(res.durability.overall_status)}",
            unsafe_allow_html=True,
        )
        dur_rows = [
            {
                "Check": c.check_name,
                "Calculated": c.calculated_value,
                "Permissible Limit": c.permissible_limit,
                "Status": c.status,
                "Classification": c.rule_classification,
                "Code Reference": c.code_reference,
                "Notes": c.details,
            }
            for c in res.durability.checks
        ]
        st.dataframe(pd.DataFrame(dur_rows), use_container_width=True, hide_index=True)
        for w in res.durability.warnings:
            st.warning(w)

    st.divider()
    st.subheader("3. Step-by-Step Engineering Calculation Sheet")
    for step in res.calculation_steps:
        unit_suffix = "" if (not step.units or step.units in step.result_display) else f" {step.units}"
        st.markdown(
            f"""
            <div class="mdp-step-box">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
                    <strong>Step {step.step_number}: {step.title}</strong>
                    <span class="mdp-badge mdp-badge-neutral">{step.rule_classification}</span>
                </div>
                <div class="mdp-mono" style="margin-top:0.35rem;">Formula: {step.formula}</div>
                <div class="mdp-mono" style="margin-top:0.2rem;">Substituted: {step.substituted}</div>
                <div style="margin-top:0.3rem;"><strong>Result:</strong> {step.result_display}{unit_suffix} &nbsp;|&nbsp; <small>{step.code_reference}</small></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
