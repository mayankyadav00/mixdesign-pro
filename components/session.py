"""Session state helpers, DB bootstrap, and verified BIS preset definitions."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

import streamlit as st

from database.db import init_db, list_mixes, save_mix
from engine import MixDesignInput, MixDesignResult, calculate_mix_design


def get_workspace_session_id() -> str:
    """Return an isolated per-browser-session workspace ID for SQLite queries."""
    if "workspace_session_id" not in st.session_state:
        st.session_state.workspace_session_id = f"sess_{uuid.uuid4().hex[:12]}"
    return str(st.session_state.workspace_session_id)


def ensure_session_state() -> None:
    """Initialize SQLite DB and Streamlit session keys once per session."""
    get_workspace_session_id()
    if "db_ready" not in st.session_state:
        init_db()
        st.session_state.db_ready = True

    if "theme" not in st.session_state:
        st.session_state.theme = "light"

    if "current_page" not in st.session_state:
        st.session_state.current_page = "Dashboard"

    if "wizard_step" not in st.session_state:
        st.session_state.wizard_step = 1

    if "draft_input" not in st.session_state:
        st.session_state.draft_input = MixDesignInput(
            project_name="Commercial Building Frame",
            mix_name="M40 Trial Mix 1",
            methodology="ordinary_standard",
            grade="M40",
            cement_type="OPC 43",
            exposure="Severe",
            concrete_type="Reinforced",
            msa_mm=20.0,
            fine_aggregate_zone="Zone II",
            required_slump_mm=100.0,
            is_pumpable=True,
            pumpable_ca_reduction_pct=10.0,
            admixture_type="Superplasticizer - Normal",
            admixture_dosage_pct=1.0,
            admixture_water_reduction_pct=23.0,
            fly_ash_pct=25.0,
            cementitious_increase_pct=10.0,
        )

    if "active_result" not in st.session_state:
        st.session_state.active_result = calculate_mix_design(st.session_state.draft_input)

    if "latest_opt_result" not in st.session_state:
        st.session_state.latest_opt_result = None


def set_active_mix(inp: MixDesignInput, result: MixDesignResult | None = None) -> MixDesignResult:
    """Update draft input and compute/store active MixDesignResult."""
    res = result if result is not None else calculate_mix_design(inp)
    st.session_state.draft_input = inp
    st.session_state.active_result = res
    return res


def get_bis_benchmark_inputs() -> list[tuple[str, MixDesignInput]]:
    """Construct verified MixDesignInput presets corresponding to IS 10262:2019 Annexes A-F."""
    return [
        (
            "Annex A — M40 PPC (Non-pumpable, Dry)",
            MixDesignInput(
                project_name="IS 10262 Annex A Benchmark",
                mix_name="Annex-A M40 PPC",
                methodology="ordinary_standard",
                grade="M40",
                cement_type="PPC",
                cement_sg=2.88,
                msa_mm=20.0,
                exposure="Severe",
                concrete_type="Reinforced",
                required_slump_mm=75.0,
                is_pumpable=False,
                site_control="Good",
                coarse_aggregate_shape="Angular",
                coarse_aggregate_sg=2.74,
                coarse_aggregate_absorption_pct=0.5,
                coarse_aggregate_moisture_pct=0.0,
                fine_aggregate_zone="Zone II",
                fine_aggregate_sg=2.65,
                fine_aggregate_absorption_pct=1.0,
                fine_aggregate_moisture_pct=0.0,
                admixture_type="Superplasticizer - Normal",
                admixture_dosage_pct=1.0,
                admixture_sg=1.145,
                admixture_water_reduction_pct=23.0,
                manual_w_c_override=0.36,
                round_intermediate_bis_style=True,
            ),
        ),
        (
            "Annex B — M40 OPC + 30% Fly Ash (Pumpable, Wet)",
            MixDesignInput(
                project_name="IS 10262 Annex B Benchmark",
                mix_name="Annex-B M40 FA30",
                methodology="ordinary_standard",
                grade="M40",
                cement_type="OPC 43",
                cement_sg=3.15,
                fly_ash_pct=30.0,
                fly_ash_sg=2.2,
                cementitious_increase_pct=10.0,
                msa_mm=20.0,
                exposure="Severe",
                concrete_type="Reinforced",
                required_slump_mm=120.0,
                is_pumpable=True,
                pumpable_ca_reduction_pct=10.0,
                coarse_aggregate_sg=2.74,
                coarse_aggregate_absorption_pct=0.5,
                coarse_aggregate_moisture_pct=2.0,
                fine_aggregate_zone="Zone II",
                fine_aggregate_sg=2.65,
                fine_aggregate_absorption_pct=1.0,
                fine_aggregate_moisture_pct=5.0,
                aggregate_moisture_basis="bis_annex_b_ssd",
                admixture_type="Superplasticizer - Normal",
                admixture_dosage_pct=1.0,
                admixture_sg=1.145,
                admixture_water_reduction_pct=23.0,
                manual_w_c_override=0.36,
                round_intermediate_bis_style=True,
            ),
        ),
        (
            "Annex C — M40 OPC + 40% GGBS (Pumpable)",
            MixDesignInput(
                project_name="IS 10262 Annex C Benchmark",
                mix_name="Annex-C M40 GGBS40",
                methodology="ordinary_standard",
                grade="M40",
                cement_type="OPC 43",
                cement_sg=3.15,
                ggbs_pct=40.0,
                ggbs_sg=3.0,
                cementitious_increase_pct=0.0,
                msa_mm=20.0,
                exposure="Severe",
                concrete_type="Reinforced",
                required_slump_mm=120.0,
                is_pumpable=True,
                pumpable_ca_reduction_pct=10.0,
                coarse_aggregate_sg=2.74,
                fine_aggregate_zone="Zone II",
                fine_aggregate_sg=2.65,
                admixture_type="Superplasticizer - Normal",
                admixture_dosage_pct=1.0,
                admixture_sg=1.145,
                admixture_water_reduction_pct=23.0,
                manual_w_c_override=0.36,
                round_intermediate_bis_style=True,
            ),
        ),
        (
            "Annex D — M70 HSC (OPC 53 + 15% FA + 5% SF)",
            MixDesignInput(
                project_name="IS 10262 Annex D Benchmark",
                mix_name="Annex-D M70 HSC",
                methodology="high_strength",
                grade="M70",
                cement_type="OPC 53",
                cement_sg=3.15,
                fly_ash_pct=15.0,
                fly_ash_sg=2.2,
                silica_fume_pct=5.0,
                silica_fume_sg=2.2,
                cementitious_increase_pct=10.0,
                msa_mm=20.0,
                exposure="Severe",
                concrete_type="Reinforced",
                required_slump_mm=120.0,
                is_pumpable=True,
                pumpable_ca_reduction_pct=0.0,
                coarse_aggregate_sg=2.74,
                fine_aggregate_zone="Zone II",
                fine_aggregate_sg=2.65,
                admixture_type="Superplasticizer - PCE",
                admixture_dosage_pct=0.5,
                admixture_sg=1.08,
                admixture_water_reduction_pct=30.0,
                hsc_table8_interpolation="step_up",
                round_intermediate_bis_style=True,
            ),
        ),
        (
            "Annex E — M30 SCC (OPC 43 + 35% Fly Ash)",
            MixDesignInput(
                project_name="IS 10262 Annex E Benchmark",
                mix_name="Annex-E M30 SCC",
                methodology="scc",
                grade="M30",
                cement_type="OPC 43",
                cement_sg=3.15,
                fly_ash_pct=35.0,
                fly_ash_sg=2.2,
                msa_mm=20.0,
                exposure="Severe",
                concrete_type="Reinforced",
                coarse_aggregate_sg=2.74,
                fine_aggregate_zone="Zone II",
                fine_aggregate_sg=2.65,
                admixture_type="Superplasticizer - PCE",
                admixture_dosage_pct=0.6,
                admixture_sg=1.08,
                scc_initial_water_kg_m3=190.0,
                scc_powder_content_kg_m3=520.0,
                scc_fa_fines_lt_0_125mm_pct=8.0,
                scc_slump_flow_class="SF3",
                scc_viscosity_class="V1",
                scc_segregation_class="SR1",
                manual_w_c_override=0.43,
                round_intermediate_bis_style=True,
            ),
        ),
        (
            "Annex F — M15 Mass Concrete (150 mm Rounded)",
            MixDesignInput(
                project_name="IS 10262 Annex F Benchmark",
                mix_name="Annex-F M15 Mass",
                methodology="mass_concrete",
                grade="M15",
                cement_type="OPC 43",
                cement_sg=3.15,
                fly_ash_pct=25.0,
                fly_ash_sg=2.2,
                cementitious_increase_pct=15.0,
                msa_mm=150.0,
                exposure="Moderate",
                concrete_type="Plain",
                required_slump_mm=50.0,
                coarse_aggregate_shape="Rounded gravel",
                coarse_aggregate_sg=2.74,
                fine_aggregate_zone="Zone II",
                fine_aggregate_sg=2.65,
                admixture_type="None",
                admixture_dosage_pct=0.0,
                admixture_water_reduction_pct=0.0,
                round_intermediate_bis_style=True,
            ),
        ),
    ]


def seed_benchmark_mixes_if_requested() -> int:
    """Calculate and store BIS Annex benchmarks cleanly via the real engine (never hardcoded results)."""
    sid = get_workspace_session_id()
    existing_names = {r["mix_name"] for r in list_mixes(session_id=sid)}
    added = 0
    for _, inp in get_bis_benchmark_inputs():
        if inp.mix_name not in existing_names:
            res = calculate_mix_design(inp)
            if res.is_valid:
                save_mix(res, session_id=sid)
                added += 1
    return added
