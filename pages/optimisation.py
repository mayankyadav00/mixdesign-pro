"""Constrained SciPy mix optimisation studio and Pareto frontier explorer."""

from __future__ import annotations

from dataclasses import replace

import pandas as pd
import streamlit as st

from components.charts import chart_pareto_frontier
from components.session import get_workspace_session_id, set_active_mix
from components.theme import render_kpi, render_page_header
from database.db import save_mix
from engine import MixDesignInput, OptimisationConfig, optimise_mix


def render() -> None:
    render_page_header(
        "Constrained Mix Optimisation Studio",
        "Multi-objective SciPy optimization for material cost and embodied carbon under IS 456 durability constraints.",
    )
    theme = st.session_state.theme
    base: MixDesignInput = replace(st.session_state.draft_input)

    st.warning(
        "Engineering Caveat: Changing Fly Ash, GGBS, or water-reducing admixture levels modifies binder chemistry and hydration kinetics. "
        "Optimised mixes do NOT assume constant strength and are labelled as **theoretical candidates requiring laboratory strength validation**."
    )

    col_cfg, col_price = st.columns([1.15, 1.0])
    with col_cfg:
        st.subheader("Objective & Feasibility Constraints")
        obj_map = {
            "min_cost": "Minimize Material Cost (INR/m³)",
            "min_carbon": "Minimize Embodied Carbon (kgCO₂e/m³)",
            "balanced": "Balanced Cost & Embodied Carbon",
        }
        objective = st.selectbox("Optimisation Objective", list(obj_map.keys()), index=2, format_func=lambda k: obj_map[k])
        weight = 0.5
        if objective == "balanced":
            weight = st.slider("Cost Weight (0 = Carbon Priority, 1 = Cost Priority)", 0.0, 1.0, 0.5, 0.05)

        b1, b2 = st.columns(2)
        with b1:
            max_fa = st.slider("Max Fly Ash Replacement (%)", 0.0, 50.0, 35.0, 1.0)
            max_ggbs = st.slider("Max GGBS Replacement (%)", 0.0, 70.0, 50.0, 1.0)
            max_total_scm = st.slider("Max Combined SCM (%)", 0.0, 70.0, 55.0, 1.0)
        with b2:
            min_wr = st.slider("Min Admixture Water Reduction (%)", 0.0, 35.0, 10.0, 1.0)
            max_wr = st.slider("Max Admixture Water Reduction (%)", min_wr, 40.0, max(28.0, min_wr), 1.0)
            max_inc = st.slider("Max Trial Binder Increase (%)", 0.0, 20.0, 10.0, 1.0)

    with col_price:
        st.subheader("Editable Material Prices & Carbon Factors")
        st.caption("Pre-filled rates and carbon factors are illustrative Indian regional estimates; update with BOQ/EPD values.")
        p1, p2 = st.columns(2)
        with p1:
            base.price_cement_per_kg = st.number_input("Cement Cost (INR/kg)", 0.0, 50.0, float(base.price_cement_per_kg), 0.1, key="opt_pc")
            base.price_fly_ash_per_kg = st.number_input("Fly Ash Cost (INR/kg)", 0.0, 50.0, float(base.price_fly_ash_per_kg), 0.1, key="opt_pfa")
            base.price_ggbs_per_kg = st.number_input("GGBS Cost (INR/kg)", 0.0, 50.0, float(base.price_ggbs_per_kg), 0.1, key="opt_pggbs")
            base.price_admixture_per_kg = st.number_input("Admixture Cost (INR/kg)", 0.0, 500.0, float(base.price_admixture_per_kg), 1.0, key="opt_padm")
        with p2:
            base.carbon_cement_per_kg = st.number_input("Cement Carbon (kgCO₂e/kg)", 0.0, 2.0, float(base.carbon_cement_per_kg), 0.01, key="opt_cc")
            base.carbon_fly_ash_per_kg = st.number_input("Fly Ash Carbon (kgCO₂e/kg)", 0.0, 1.0, float(base.carbon_fly_ash_per_kg), 0.005, key="opt_cfa")
            base.carbon_ggbs_per_kg = st.number_input("GGBS Carbon (kgCO₂e/kg)", 0.0, 1.0, float(base.carbon_ggbs_per_kg), 0.005, key="opt_cggbs")
            base.carbon_admixture_per_kg = st.number_input("Admixture Carbon (kgCO₂e/kg)", 0.0, 5.0, float(base.carbon_admixture_per_kg), 0.05, key="opt_cadm")

    if st.button("Run Constrained Optimisation & Generate Pareto Frontier", type="primary", use_container_width=True):
        cfg = OptimisationConfig(
            objective=objective,  # type: ignore[arg-type]
            balanced_cost_weight=weight,
            max_fly_ash_pct=max_fa,
            max_ggbs_pct=max_ggbs,
            max_total_scm_pct=max_total_scm,
            min_admixture_water_reduction_pct=min_wr,
            max_admixture_water_reduction_pct=max_wr,
            allow_cementitious_increase_pct_max=max_inc,
        )
        with st.spinner("Evaluating feasible candidates via IS 10262 & SciPy SLSQP..."):
            opt = optimise_mix(base, cfg)
        st.session_state.latest_opt_result = opt
        st.session_state.draft_input = base

    opt = st.session_state.latest_opt_result
    if opt is None:
        st.info("Configure prices and bounds above, then click **Run Constrained Optimisation**.")
        return

    st.divider()
    rc = opt.recommended_candidate
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi("Feasible Candidates", f"{len(opt.feasible_candidates)}", f"{opt.infeasible_count} infeasible rejected")
    with k2:
        render_kpi("Pareto-Optimal Mixes", f"{len(opt.pareto_frontier)}", "Non-dominated cost/carbon")
    with k3:
        if rc:
            delta_cost = ((rc.cost_inr_per_m3 - opt.baseline.total_cost_inr_per_m3) / opt.baseline.total_cost_inr_per_m3 * 100.0) if opt.baseline.total_cost_inr_per_m3 else 0.0
            render_kpi("Recommended Cost", f"₹{rc.cost_inr_per_m3:,.1f}/m³", f"{delta_cost:+.1f}% vs baseline")
        else:
            render_kpi("Recommended Cost", "None feasible", "")
    with k4:
        if rc:
            delta_carb = ((rc.carbon_kgco2e_per_m3 - opt.baseline.total_carbon_kgco2e_per_m3) / opt.baseline.total_carbon_kgco2e_per_m3 * 100.0) if opt.baseline.total_carbon_kgco2e_per_m3 else 0.0
            render_kpi("Recommended Carbon", f"{rc.carbon_kgco2e_per_m3:,.1f} kgCO₂e", f"{delta_carb:+.1f}% vs baseline")
        else:
            render_kpi("Recommended Carbon", "None feasible", "")

    st.plotly_chart(chart_pareto_frontier(opt, theme=theme), use_container_width=True)

    if rc:
        st.subheader(f"Recommended Theoretical Candidate: `{rc.candidate_id}`")
        st.caption(rc.label)
        b_col1, b_col2 = st.columns(2)
        with b_col1:
            if st.button("Inspect Recommended Mix in Results", type="primary", use_container_width=True):
                set_active_mix(rc.result.inputs, rc.result)
                st.session_state.current_page = "Results"
                st.rerun()
        with b_col2:
            if st.button("Save Recommended Candidate to SQLite DB", use_container_width=True):
                save_mix(rc.result, session_id=get_workspace_session_id())
                st.success(f"Saved `{rc.candidate_id}` to your session Project History.")

    if opt.pareto_frontier:
        st.subheader("Pareto Frontier Trade-Off Table")
        pf_rows = [
            {
                "Candidate ID": c.candidate_id,
                "Fly Ash (%)": c.fly_ash_pct,
                "GGBS (%)": c.ggbs_pct,
                "Admixture WR (%)": c.admixture_water_reduction_pct,
                "Binder Increase (%)": c.cementitious_increase_pct,
                "Free w/cm": c.w_cm,
                "OPC (kg/m³)": round(c.cement_kg_m3, 1),
                "Total Binder (kg/m³)": round(c.total_binder_kg_m3, 1),
                "Water (kg/m³)": round(c.water_net_kg_m3, 1),
                "Cost (INR/m³)": round(c.cost_inr_per_m3, 1),
                "Carbon (kgCO₂e/m³)": round(c.carbon_kgco2e_per_m3, 1),
                "Durability Status": c.compliance_status,
                "Code Limits": c.result.code_compliance_status,
                "Material Suitability": c.result.material_suitability_status,
                "Lab Status": "Unvalidated (Trial Req.)",
            }
            for c in opt.pareto_frontier
        ]
        st.dataframe(pd.DataFrame(pf_rows), use_container_width=True, hide_index=True)
