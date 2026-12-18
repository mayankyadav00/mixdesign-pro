"""5-step guided Concrete Mix Design input wizard."""

from __future__ import annotations

import streamlit as st

from components.session import get_bis_benchmark_inputs, get_workspace_session_id, set_active_mix
from components.theme import render_page_header
from database.db import list_materials, save_mix
from engine import MixDesignInput, calculate_mix_design, list_supported_grades, validate_inputs

STEP_TITLES = [
    "1. Design Requirements",
    "2. Material Properties",
    "3. Admixtures & SCMs",
    "4. Cost & Carbon Data",
    "5. Review & Calculate",
]


def _render_wizard_bar(current_step: int) -> None:
    html = ['<div class="mdp-wizard-track">']
    for idx, label in enumerate(STEP_TITLES, start=1):
        cls = "mdp-wizard-step active" if idx == current_step else "mdp-wizard-step"
        html.append(f'<div class="{cls}">{label}</div>')
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def render() -> None:
    render_page_header(
        "New Concrete Trial Mix Design",
        "Guided IS 10262:2019 & IS 456:2000 proportioning workflow with Material Library integration and input validation.",
    )

    # Preset loader bar
    with st.expander("Load Verified BIS Preset or Reset Inputs", expanded=False):
        presets = get_bis_benchmark_inputs()
        p_map = {name: inp for name, inp in presets}
        c_sel, c_btn = st.columns([3, 1])
        with c_sel:
            chosen = st.selectbox("Select IS 10262:2019 Benchmark Preset", list(p_map.keys()))
        with c_btn:
            st.markdown("<div style='height:1.7rem;'></div>", unsafe_allow_html=True)
            if st.button("Load Preset", use_container_width=True):
                st.session_state.draft_input = p_map[chosen]
                st.session_state.wizard_step = 1
                st.success(f"Loaded {chosen}")
                st.rerun()

    step = int(st.session_state.wizard_step)
    _render_wizard_bar(step)
    inp: MixDesignInput = st.session_state.draft_input

    # ------------------------------------------------------------------ STEP 1
    if step == 1:
        st.subheader("Step 1 · Project & Design Requirements")
        col1, col2, col3 = st.columns(3)
        with col1:
            inp.project_name = st.text_input("Project Title", value=inp.project_name)
            inp.mix_name = st.text_input("Trial Mix Identifier", value=inp.mix_name)
            method_labels = {
                "ordinary_standard": "Ordinary / Standard (IS 10262 Sec 5)",
                "high_strength": "High Strength M65+ (IS 10262 Sec 6)",
                "scc": "Self-Compacting Concrete (IS 10262 Sec 8)",
                "mass_concrete": "Mass Concrete (IS 10262 Sec 9)",
            }
            m_keys = list(method_labels.keys())
            inp.methodology = st.selectbox(
                "Design Methodology",
                m_keys,
                index=m_keys.index(inp.methodology) if inp.methodology in m_keys else 0,
                format_func=lambda k: method_labels[k],
            )
        with col2:
            grades = list_supported_grades()
            inp.grade = st.selectbox(
                "Concrete Grade (IS 456 Table 2)",
                grades,
                index=grades.index(inp.grade) if inp.grade in grades else grades.index("M40"),
            )
            exposures = ["Mild", "Moderate", "Severe", "Very severe", "Extreme"]
            inp.exposure = st.selectbox("Exposure Condition (IS 456 Table 3)", exposures, index=exposures.index(inp.exposure))
            ctypes = ["Reinforced", "Plain"]
            inp.concrete_type = st.selectbox("Structural Category", ctypes, index=ctypes.index(inp.concrete_type))
        with col3:
            msa_choices = [10.0, 12.5, 20.0, 40.0, 80.0, 150.0]
            msa_idx = msa_choices.index(inp.msa_mm) if inp.msa_mm in msa_choices else 2
            inp.msa_mm = st.selectbox("Nominal Maximum Aggregate Size (mm)", msa_choices, index=msa_idx)
            inp.required_slump_mm = st.number_input(
                "Target Workability Slump (mm)",
                min_value=0.0,
                max_value=300.0,
                value=float(inp.required_slump_mm),
                step=5.0,
                disabled=(inp.methodology == "scc"),
            )
            inp.is_pumpable = st.checkbox("Pumpable Concrete Placing Method", value=bool(inp.is_pumpable))
            if inp.is_pumpable:
                max_red = 5.0 if inp.methodology == "high_strength" else 10.0
                cur_red = float(inp.pumpable_ca_reduction_pct) if inp.pumpable_ca_reduction_pct is not None else max_red
                inp.pumpable_ca_reduction_pct = st.slider(
                    "Coarse Aggregate Pumpability Reduction (%)",
                    min_value=0.0,
                    max_value=max_red,
                    value=min(cur_red, max_red),
                    step=1.0,
                    help="IS 10262 Cl. 5.5.2 (up to 10%) / Cl. 6.2.7.2 (up to 5% for HSC).",
                )

        st.markdown("#### Strength & Environmental Details")
        s1, s2, s3 = st.columns(3)
        with s1:
            sd_modes = ["assumed", "site_records"]
            inp.std_dev_mode = st.radio(
                "Standard Deviation Basis (IS 10262 Cl. 4.2.1)",
                sd_modes,
                index=sd_modes.index(inp.std_dev_mode),
                format_func=lambda k: "Assumed (Table 2)" if k == "assumed" else "Site Test Records (>= 30 samples)",
            )
            if inp.std_dev_mode == "assumed":
                sc = ["Good", "Fair"]
                inp.site_control = st.selectbox("Degree of Site Control", sc, index=sc.index(inp.site_control))
            else:
                inp.site_std_dev_mpa = st.number_input(
                    "Site Standard Deviation S (N/mm²)",
                    min_value=0.5,
                    max_value=15.0,
                    value=float(inp.site_std_dev_mpa or 4.5),
                    step=0.1,
                )
        with s2:
            inp.coastal_or_seawater = st.checkbox(
                "Coastal / Seawater Exposure (IS 456 Cl. 8.2.8)", value=bool(inp.coastal_or_seawater)
            )
            sul_opts = [None, 1, 2, 3, 4, 5]
            inp.sulphate_class = st.selectbox(
                "Soil / Groundwater Sulphate Class (IS 456 Table 4)",
                sul_opts,
                index=sul_opts.index(inp.sulphate_class) if inp.sulphate_class in sul_opts else 0,
                format_func=lambda k: "Not specified / Class 1" if k is None else f"Class {k}",
            )
        with s3:
            if inp.methodology == "scc":
                inp.scc_initial_water_kg_m3 = st.number_input(
                    "SCC Initial Water Content (kg/m³)", 150.0, 220.0, float(inp.scc_initial_water_kg_m3), 5.0
                )
                inp.scc_powder_content_kg_m3 = st.number_input(
                    "SCC Target Powder Content (kg/m³)", 300.0, 700.0, float(inp.scc_powder_content_kg_m3), 10.0
                )
                inp.scc_fa_fines_lt_0_125mm_pct = st.number_input(
                    "Fine Agg. < 0.125 mm Fines (%)", 0.5, 30.0, float(inp.scc_fa_fines_lt_0_125mm_pct), 0.5
                )

    # ------------------------------------------------------------------ STEP 2
    elif step == 2:
        st.subheader("Step 2 · Material Properties & Aggregate State")
        mats = list_materials(session_id=get_workspace_session_id())
        if mats:
            with st.expander("Apply Material Specific Gravity & Moisture Defaults from Library", expanded=False):
                cements = [m for m in mats if m["category"] == "Cement"]
                fas = [m for m in mats if m["category"] == "Fine Aggregate"]
                cas = [m for m in mats if m["category"] == "Coarse Aggregate"]
                m1, m2, m3 = st.columns(3)
                with m1:
                    if cements:
                        c_sel = st.selectbox("Library Cement", cements, format_func=lambda x: x["name"])
                        if st.button("Load Cement Properties", key="load_cem_lib"):
                            inp.cement_sg = float(c_sel["specific_gravity"])
                            inp.price_cement_per_kg = float(c_sel["unit_price_inr_per_kg"])
                            inp.carbon_cement_per_kg = float(c_sel["carbon_factor_kgco2e_per_kg"])
                            st.success(f"Loaded {c_sel['name']}")
                with m2:
                    if fas:
                        fa_sel = st.selectbox("Library Fine Aggregate", fas, format_func=lambda x: x["name"])
                        if st.button("Load Fine Agg Properties", key="load_fa_lib"):
                            inp.fine_aggregate_sg = float(fa_sel["specific_gravity"])
                            inp.fine_aggregate_absorption_pct = float(fa_sel["water_absorption_pct"])
                            inp.fine_aggregate_moisture_pct = float(fa_sel["moisture_content_pct"])
                            inp.price_fine_aggregate_per_kg = float(fa_sel["unit_price_inr_per_kg"])
                            inp.carbon_fine_aggregate_per_kg = float(fa_sel["carbon_factor_kgco2e_per_kg"])
                            st.success(f"Loaded {fa_sel['name']}")
                with m3:
                    if cas:
                        ca_sel = st.selectbox("Library Coarse Aggregate", cas, format_func=lambda x: x["name"])
                        if st.button("Load Coarse Agg Properties", key="load_ca_lib"):
                            inp.coarse_aggregate_sg = float(ca_sel["specific_gravity"])
                            inp.coarse_aggregate_absorption_pct = float(ca_sel["water_absorption_pct"])
                            inp.coarse_aggregate_moisture_pct = float(ca_sel["moisture_content_pct"])
                            inp.price_coarse_aggregate_per_kg = float(ca_sel["unit_price_inr_per_kg"])
                            inp.carbon_coarse_aggregate_per_kg = float(ca_sel["carbon_factor_kgco2e_per_kg"])
                            st.success(f"Loaded {ca_sel['name']}")

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("##### Cement")
            ctypes = ["OPC 33", "OPC 43", "OPC 53", "PPC", "PSC", "SRPC"]
            inp.cement_type = st.selectbox(
                "Cement Type", ctypes, index=ctypes.index(inp.cement_type) if inp.cement_type in ctypes else 1
            )
            inp.cement_sg = st.number_input("Cement Specific Gravity", 2.50, 3.30, float(inp.cement_sg), 0.01)
            use_manual_wc = st.checkbox(
                "Override w/c manually (experimental curve)", value=inp.manual_w_c_override is not None
            )
            if use_manual_wc:
                inp.manual_w_c_override = st.number_input(
                    "Experimental / Manual Free w/c", 0.20, 0.80, float(inp.manual_w_c_override or 0.40), 0.01
                )
            else:
                inp.manual_w_c_override = None

        with c2:
            st.markdown("##### Fine Aggregate")
            zones = ["Zone I", "Zone II", "Zone III", "Zone IV"]
            inp.fine_aggregate_zone = st.selectbox(
                "Fine Aggregate Grading Zone (IS 383)", zones, index=zones.index(inp.fine_aggregate_zone)
            )
            inp.fine_aggregate_sg = st.number_input("Fine Aggregate SG (SSD)", 2.20, 3.00, float(inp.fine_aggregate_sg), 0.01)
            inp.fine_aggregate_absorption_pct = st.number_input(
                "Fine Aggregate Water Absorption (%)", 0.0, 10.0, float(inp.fine_aggregate_absorption_pct), 0.1
            )
            inp.fine_aggregate_moisture_pct = st.number_input(
                "Fine Aggregate Total Field Moisture (%)", 0.0, 15.0, float(inp.fine_aggregate_moisture_pct), 0.1
            )

        with c3:
            st.markdown("##### Coarse Aggregate & Air")
            shapes = ["Angular", "Sub-angular", "Gravel with some crushed particles", "Rounded gravel"]
            inp.coarse_aggregate_shape = st.selectbox(
                "Coarse Aggregate Particle Shape", shapes, index=shapes.index(inp.coarse_aggregate_shape)
            )
            inp.coarse_aggregate_sg = st.number_input(
                "Coarse Aggregate SG (SSD)", 2.20, 3.10, float(inp.coarse_aggregate_sg), 0.01
            )
            inp.coarse_aggregate_absorption_pct = st.number_input(
                "Coarse Aggregate Water Absorption (%)", 0.0, 10.0, float(inp.coarse_aggregate_absorption_pct), 0.1
            )
            inp.coarse_aggregate_moisture_pct = st.number_input(
                "Coarse Aggregate Total Field Moisture (%)", 0.0, 15.0, float(inp.coarse_aggregate_moisture_pct), 0.1
            )
            basis_opts = ["oven_dry", "bis_annex_b_ssd"]
            inp.aggregate_moisture_basis = st.selectbox(
                "Moisture Conversion Basis",
                basis_opts,
                index=basis_opts.index(inp.aggregate_moisture_basis),
                format_func=lambda b: "Oven-Dry Basis (IS 2386 Part 3, Recommended)" if b == "oven_dry" else "BIS Annex B-11 SSD Wet Shortcut",
            )

    # ------------------------------------------------------------------ STEP 3
    elif step == 3:
        st.subheader("Step 3 · Chemical Admixtures & Supplementary Cementitious Materials")
        a1, a2 = st.columns(2)
        with a1:
            st.markdown("##### Chemical Admixture (IS 9103:1999)")
            adm_types = [
                "None",
                "Plasticizer",
                "Superplasticizer - Normal",
                "Superplasticizer - Retarding",
                "Superplasticizer - PCE",
            ]
            inp.admixture_type = st.selectbox(
                "Admixture Type",
                adm_types,
                index=adm_types.index(inp.admixture_type) if inp.admixture_type in adm_types else 2,
            )
            if inp.admixture_type != "None":
                inp.admixture_dosage_pct = st.number_input(
                    "Dosage (% by mass of cementitious)", 0.0, 4.0, float(inp.admixture_dosage_pct), 0.05
                )
                inp.admixture_sg = st.number_input("Admixture Specific Gravity", 1.00, 1.35, float(inp.admixture_sg), 0.005)
                inp.admixture_water_reduction_pct = st.number_input(
                    "Achieved Water Reduction (%)",
                    0.0,
                    45.0,
                    float(inp.admixture_water_reduction_pct),
                    1.0,
                    help="Typical: Plasticizer 5-12%, Normal SP up to 23%, PCE up to 30%+. Verify via trial batch.",
                )
                account_adm_water = st.checkbox(
                    "Account for water contributed by liquid admixture (IS 10262 Cl. 5.1.1 Note)",
                    value=inp.admixture_dry_content_pct is not None,
                )
                if account_adm_water:
                    inp.admixture_dry_content_pct = st.number_input(
                        "Admixture Dry Solids Content (%)",
                        1.0,
                        100.0,
                        float(inp.admixture_dry_content_pct or 40.0),
                        1.0,
                        help="Remaining (100 - dry%) mass is deducted from SSD batch water without double counting.",
                    )
                else:
                    inp.admixture_dry_content_pct = None
            else:
                inp.admixture_dosage_pct = 0.0
                inp.admixture_water_reduction_pct = 0.0
                inp.admixture_dry_content_pct = None

        with a2:
            st.markdown("##### Supplementary Cementitious Materials (SCMs)")
            inp.fly_ash_pct = st.slider(
                "Fly Ash Replacement (% of total binder)", 0.0, 50.0, float(inp.fly_ash_pct), 1.0
            )
            if inp.fly_ash_pct > 0:
                inp.fly_ash_sg = st.number_input("Fly Ash Specific Gravity", 1.80, 2.70, float(inp.fly_ash_sg), 0.01)

            inp.ggbs_pct = st.slider(
                "GGBS Replacement (% of total binder)", 0.0, 70.0, float(inp.ggbs_pct), 1.0
            )
            if inp.ggbs_pct > 0:
                inp.ggbs_sg = st.number_input("GGBS Specific Gravity", 2.50, 3.20, float(inp.ggbs_sg), 0.01)

            inp.silica_fume_pct = st.slider(
                "Silica Fume Replacement (% of total binder)", 0.0, 15.0, float(inp.silica_fume_pct), 0.5
            )
            if inp.silica_fume_pct > 0:
                inp.silica_fume_sg = st.number_input(
                    "Silica Fume Specific Gravity", 2.00, 2.50, float(inp.silica_fume_sg), 0.01
                )

            inp.cementitious_increase_pct = st.slider(
                "Trial Cementitious Content Increase (%)",
                0.0,
                25.0,
                float(inp.cementitious_increase_pct),
                1.0,
                help="IS 10262 Cl. 5.4.1 / Annex B recommends optional +10% trial increase with fly ash.",
            )

    # ------------------------------------------------------------------ STEP 4
    elif step == 4:
        st.subheader("Step 4 · Material Unit Prices & Embodied Carbon Factors")
        st.info(
            "Default values are **illustrative Indian regional estimates** (clearly flagged in reports). Edit with project-specific BOQ quotes and EPDs for engineering decisions."
        )
        p1, p2 = st.columns(2)
        with p1:
            st.markdown("##### Unit Cost (INR / kg)")
            inp.price_cement_per_kg = st.number_input("Cement (INR/kg)", 0.0, 50.0, float(inp.price_cement_per_kg), 0.1)
            inp.price_fly_ash_per_kg = st.number_input("Fly Ash (INR/kg)", 0.0, 50.0, float(inp.price_fly_ash_per_kg), 0.1)
            inp.price_ggbs_per_kg = st.number_input("GGBS (INR/kg)", 0.0, 50.0, float(inp.price_ggbs_per_kg), 0.1)
            inp.price_silica_fume_per_kg = st.number_input(
                "Silica Fume (INR/kg)", 0.0, 200.0, float(inp.price_silica_fume_per_kg), 0.5
            )
            inp.price_fine_aggregate_per_kg = st.number_input(
                "Fine Aggregate (INR/kg)", 0.0, 20.0, float(inp.price_fine_aggregate_per_kg), 0.05
            )
            inp.price_coarse_aggregate_per_kg = st.number_input(
                "Coarse Aggregate (INR/kg)", 0.0, 20.0, float(inp.price_coarse_aggregate_per_kg), 0.05
            )
            inp.price_water_per_kg = st.number_input("Mixing Water (INR/kg)", 0.0, 5.0, float(inp.price_water_per_kg), 0.01)
            inp.price_admixture_per_kg = st.number_input(
                "Chemical Admixture (INR/kg)", 0.0, 500.0, float(inp.price_admixture_per_kg), 1.0
            )
        with p2:
            st.markdown("##### Cradle-to-Gate Embodied Carbon (kgCO₂e / kg)")
            inp.carbon_cement_per_kg = st.number_input(
                "Cement Carbon Factor (kgCO₂e/kg)", 0.0, 2.0, float(inp.carbon_cement_per_kg), 0.01
            )
            inp.carbon_fly_ash_per_kg = st.number_input(
                "Fly Ash Carbon Factor (kgCO₂e/kg)", 0.0, 1.0, float(inp.carbon_fly_ash_per_kg), 0.005
            )
            inp.carbon_ggbs_per_kg = st.number_input(
                "GGBS Carbon Factor (kgCO₂e/kg)", 0.0, 1.0, float(inp.carbon_ggbs_per_kg), 0.005
            )
            inp.carbon_silica_fume_per_kg = st.number_input(
                "Silica Fume Carbon Factor (kgCO₂e/kg)", 0.0, 1.0, float(inp.carbon_silica_fume_per_kg), 0.005
            )
            inp.carbon_fine_aggregate_per_kg = st.number_input(
                "Fine Aggregate Carbon Factor (kgCO₂e/kg)", 0.0, 0.5, float(inp.carbon_fine_aggregate_per_kg), 0.001
            )
            inp.carbon_coarse_aggregate_per_kg = st.number_input(
                "Coarse Aggregate Carbon Factor (kgCO₂e/kg)", 0.0, 0.5, float(inp.carbon_coarse_aggregate_per_kg), 0.001
            )
            inp.carbon_water_per_kg = st.number_input(
                "Water Carbon Factor (kgCO₂e/kg)", 0.0, 0.1, float(inp.carbon_water_per_kg), 0.0001, format="%.4f"
            )
            inp.carbon_admixture_per_kg = st.number_input(
                "Admixture Carbon Factor (kgCO₂e/kg)", 0.0, 5.0, float(inp.carbon_admixture_per_kg), 0.05
            )

    # ------------------------------------------------------------------ STEP 5
    else:
        st.subheader("Step 5 · Review Parameters & Run Mix Design Engine")
        errs = validate_inputs(inp)
        if errs:
            for e in errs:
                st.error(e)
        else:
            st.success("All physical input checks passed. Ready to compute IS 10262:2019 trial mix.")

        r1, r2, r3 = st.columns(3)
        with r1:
            st.markdown("**Design Basis**")
            st.write(
                f"- Project: `{inp.project_name}`\n"
                f"- Mix ID: `{inp.mix_name}`\n"
                f"- Method: `{inp.methodology}`\n"
                f"- Grade / Type: `{inp.grade}` ({inp.concrete_type})\n"
                f"- Exposure: `{inp.exposure}`\n"
                f"- Slump / MSA: `{inp.required_slump_mm:g} mm` / `{inp.msa_mm:g} mm`"
            )
        with r2:
            st.markdown("**Materials**")
            st.write(
                f"- Cement: `{inp.cement_type}` (SG {inp.cement_sg})\n"
                f"- Fine Agg: `{inp.fine_aggregate_zone}` (SG {inp.fine_aggregate_sg}, Abs {inp.fine_aggregate_absorption_pct}%, Moist {inp.fine_aggregate_moisture_pct}%)\n"
                f"- Coarse Agg: `{inp.coarse_aggregate_shape}` (SG {inp.coarse_aggregate_sg}, Abs {inp.coarse_aggregate_absorption_pct}%, Moist {inp.coarse_aggregate_moisture_pct}%)"
            )
        with r3:
            st.markdown("**Admixtures & SCMs**")
            st.write(
                f"- Admixture: `{inp.admixture_type}` ({inp.admixture_dosage_pct}%, WR {inp.admixture_water_reduction_pct}%)\n"
                f"- Fly Ash / GGBS / SF: `{inp.fly_ash_pct}%` / `{inp.ggbs_pct}%` / `{inp.silica_fume_pct}%`\n"
                f"- Trial Binder Increase: `+{inp.cementitious_increase_pct}%`"
            )

        save_to_db = st.checkbox("Also save calculated trial mix to SQLite Project History", value=True)
        if st.button("Calculate Trial Mix Proportions", type="primary", use_container_width=True, disabled=bool(errs)):
            res = calculate_mix_design(inp)
            set_active_mix(inp, res)
            if res.is_valid and save_to_db:
                save_mix(res, session_id=get_workspace_session_id())
            st.session_state.current_page = "Results"
            st.rerun()

    st.session_state.draft_input = inp
    st.divider()
    b_left, b_mid, b_right = st.columns([1, 2, 1])
    with b_left:
        if step > 1 and st.button("← Previous Step", use_container_width=True):
            st.session_state.wizard_step = step - 1
            st.rerun()
    with b_right:
        if step < 5 and st.button("Next Step →", type="primary", use_container_width=True):
            st.session_state.wizard_step = step + 1
            st.rerun()
