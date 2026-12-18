"""Regression tests covering all engineering, numerical, validation, optimisation, and deployment audit findings."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest
from openpyxl import load_workbook

from database.db import (
    delete_material,
    delete_mix,
    duplicate_mix,
    get_mix,
    init_db,
    list_comparisons,
    list_materials,
    list_mixes,
    rename_mix,
    save_comparison,
    save_material,
    save_mix,
)
from engine import MixDesignInput, OptimisationConfig, calculate_mix_design, optimise_mix, validate_inputs
from engine.durability import evaluate_durability
from engine.moisture import adjust_aggregate_for_moisture
from reports import generate_csv_bytes, generate_excel_bytes, generate_mix_pdf_bytes


def test_audit_1_negative_site_batching_water_rejected():
    # Excessively wet aggregates making site mixing water < 0 must be rejected as infeasible
    wet_inp = MixDesignInput(
        grade="M40",
        cement_type="OPC 43",
        exposure="Severe",
        concrete_type="Reinforced",
        required_slump_mm=50.0,
        admixture_type="Superplasticizer - PCE",
        admixture_dosage_pct=1.0,
        admixture_water_reduction_pct=30.0,
        coarse_aggregate_absorption_pct=0.5,
        coarse_aggregate_moisture_pct=8.0,
        fine_aggregate_absorption_pct=1.0,
        fine_aggregate_moisture_pct=14.0,
    )
    res = calculate_mix_design(wet_inp)
    assert not res.is_valid
    assert res.mathematical_validity_status == "Invalid"
    assert any("negative" in err.lower() for err in res.validation_errors)


def test_audit_2_admixture_cross_field_validation():
    # Zero dosage with nonzero water reduction must fail validation
    zero_dosage = MixDesignInput(
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=0.0,
        admixture_water_reduction_pct=20.0,
    )
    errs = validate_inputs(zero_dosage)
    assert any("zero admixture dosage" in e.lower() for e in errs)
    assert not calculate_mix_design(zero_dosage).is_valid

    # AdmixtureType='None' with nonzero dosage / dry content must fail
    none_with_vals = MixDesignInput(
        admixture_type="None",
        admixture_dosage_pct=0.5,
        admixture_water_reduction_pct=10.0,
        admixture_dry_content_pct=40.0,
    )
    errs_none = validate_inputs(none_with_vals)
    assert len(errs_none) >= 1
    assert not calculate_mix_design(none_with_vals).is_valid

    # Out-of-range dry content <= 0 or > 100
    bad_dry = MixDesignInput(
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=1.0,
        admixture_water_reduction_pct=20.0,
        admixture_dry_content_pct=0.0,
    )
    assert not calculate_mix_design(bad_dry).is_valid


def test_audit_3_excessive_scm_and_suitability_constraints():
    # 60% Fly Ash on Ordinary OPC M40 should NEVER receive overall Pass / is_compliant
    excess_fa = MixDesignInput(
        grade="M40",
        cement_type="OPC 43",
        exposure="Severe",
        concrete_type="Reinforced",
        fly_ash_pct=60.0,
        cementitious_increase_pct=10.0,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=1.0,
        admixture_water_reduction_pct=23.0,
    )
    res_fa = calculate_mix_design(excess_fa)
    assert res_fa.is_valid
    assert res_fa.material_suitability_status == "Verification Required"
    assert res_fa.durability is not None
    assert res_fa.durability.overall_status == "Verification Required"
    assert not res_fa.durability.is_compliant

    # 70% GGBS without external IS 455 / lab trials -> Verification Required
    excess_ggbs = MixDesignInput(
        grade="M40",
        cement_type="OPC 43",
        exposure="Severe",
        concrete_type="Reinforced",
        ggbs_pct=70.0,
    )
    res_gg = calculate_mix_design(excess_ggbs)
    assert res_gg.material_suitability_status == "Verification Required"
    assert res_gg.durability is not None and not res_gg.durability.is_compliant

    # 15% Silica fume exceeds 5-10% per IS 456 Amend 2 Cl. 5.2.1.2 & IS 10262 Table 9
    excess_sf = MixDesignInput(
        methodology="high_strength",
        grade="M70",
        cement_type="OPC 53",
        exposure="Severe",
        concrete_type="Reinforced",
        fly_ash_pct=15.0,
        silica_fume_pct=15.0,
        admixture_type="Superplasticizer - PCE",
        admixture_dosage_pct=0.8,
        admixture_water_reduction_pct=28.0,
    )
    res_sf = calculate_mix_design(excess_sf)
    assert res_sf.material_suitability_status == "Verification Required"
    assert res_sf.durability is not None and not res_sf.durability.is_compliant

    # Blended PPC + additional site Fly Ash -> Verification Required (double blending guard)
    double_blend = MixDesignInput(
        grade="M35",
        cement_type="PPC",
        fly_ash_pct=20.0,
    )
    res_db = calculate_mix_design(double_blend)
    assert res_db.material_suitability_status == "Verification Required"


def test_audit_4_admixture_dry_content_water_accounting_no_double_count():
    inp_dry = MixDesignInput(
        grade="M40",
        cement_type="OPC 43",
        exposure="Severe",
        concrete_type="Reinforced",
        required_slump_mm=100.0,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=2.0,
        admixture_sg=1.15,
        admixture_water_reduction_pct=22.0,
        admixture_dry_content_pct=40.0,
        coarse_aggregate_absorption_pct=0.5,
        coarse_aggregate_moisture_pct=0.5,
        fine_aggregate_absorption_pct=1.0,
        fine_aggregate_moisture_pct=1.0,
    )
    res = calculate_mix_design(inp_dry)
    assert res.is_valid
    # 40% dry solids -> 60% liquid admixture mass is water
    assert res.admixture_water_kg_m3 == pytest.approx(res.admixture_kg_m3 * 0.60, abs=0.05)
    assert res.batching_water_ssd_kg_m3 == pytest.approx(
        res.water_net_ssd_kg_m3 - res.admixture_water_kg_m3, abs=0.05
    )
    # Volume of 'Water' must reflect added batching water only (not double-counting admixture water)
    assert res.volumes_m3["Water"] == pytest.approx(res.batching_water_ssd_kg_m3 / 1000.0, abs=1e-4)
    assert abs(res.volume_balance_error_m3) < 0.0005
    # w/cm stays governed by total paste water (batching water + admixture water) / binder
    recomputed_wc = (res.batching_water_ssd_kg_m3 + res.admixture_water_kg_m3) / res.total_cementitious_kg_m3
    assert res.final_w_cm == pytest.approx(recomputed_wc, abs=1e-3)


def test_audit_4b_unspecified_admixture_water_near_durability_limit_blocks_pass():
    # M25 Moderate has max w/c 0.50; strength-governed w/c is ~0.485 (within 0.02 of 0.50).
    # Without admixture_dry_content_pct, verification warning MUST trigger Verification Required (never Pass).
    unaccounted = MixDesignInput(
        grade="M25",
        exposure="Moderate",
        concrete_type="Reinforced",
        msa_mm=20.0,
        fine_aggregate_zone="Zone II",
        required_slump_mm=75.0,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=0.8,
        admixture_water_reduction_pct=20.0,
        admixture_dry_content_pct=None,
    )
    res_un = calculate_mix_design(unaccounted)
    assert res_un.is_valid
    assert any("liquid admixture" in f.lower() for f in res_un.verification_flags)
    assert res_un.material_suitability_status == "Verification Required"
    assert res_un.durability is not None
    assert res_un.durability.overall_status == "Verification Required"
    assert not res_un.durability.is_compliant

    # Once admixture dry solids content is accounted for, overall status becomes Pass
    accounted = MixDesignInput(**{**unaccounted.to_dict(), "admixture_dry_content_pct": 40.0})
    res_acc = calculate_mix_design(accounted)
    assert res_acc.is_valid
    assert not any("liquid admixture" in f.lower() for f in res_acc.verification_flags)
    assert res_acc.durability is not None
    assert res_acc.durability.overall_status == "Pass"
    assert res_acc.durability.is_compliant


def test_audit_5_full_precision_durability_check_catches_marginal_exceedance():
    # Severe RCC allows max w/cm = 0.45. Actual 0.4504 (previously rounded to 0.450!) MUST fail.
    inp = MixDesignInput(grade="M30", exposure="Severe", concrete_type="Reinforced")
    dur = evaluate_durability(
        inputs=inp,
        f_ck_mpa=30.0,
        adopted_w_cm=0.4504,
        total_cementitious_kg_m3=360.0,
        opc_cement_kg_m3=360.0,
    )
    assert dur.code_compliance_status == "Fail"
    assert dur.overall_status == "Fail"
    assert not dur.is_compliant
    wc_check = next(c for c in dur.checks if "Water-Cement" in c.check_name)
    assert wc_check.status == "Fail"
    assert "0.4504" in wc_check.calculated_value


def test_audit_6_numerical_and_physical_input_validation():
    bad_price = MixDesignInput(price_cement_per_kg=-1.0)
    assert not calculate_mix_design(bad_price).is_valid

    bad_carbon = MixDesignInput(carbon_fly_ash_per_kg=-0.05)
    assert not calculate_mix_design(bad_carbon).is_valid

    bad_nan = MixDesignInput(cement_sg=float("nan"))
    assert not calculate_mix_design(bad_nan).is_valid

    bad_inf = MixDesignInput(required_slump_mm=float("inf"))
    assert not calculate_mix_design(bad_inf).is_valid

    bad_abs = MixDesignInput(fine_aggregate_absorption_pct=75.0)
    assert not calculate_mix_design(bad_abs).is_valid

    bad_sulphate = MixDesignInput(sulphate_class=9)
    assert not calculate_mix_design(bad_sulphate).is_valid


def test_audit_7_consistent_oven_dry_moisture_conservation():
    m_ssd = 1000.0
    abs_pct = 2.0
    m_od = m_ssd / (1.0 + abs_pct / 100.0)
    absorbed_water_ssd = m_ssd - m_od

    prev_site = 0.0
    # Continuity and exact water balance across Dry -> Sub-SSD -> SSD -> Wet
    for moist in (0.0, 1.0, 2.0, 6.0):
        m_site, d_w, _ = adjust_aggregate_for_moisture(
            m_ssd, abs_pct, moist, round_mass=False, moisture_basis="oven_dry"
        )
        water_in_stockpile_agg = m_site - m_od
        assert water_in_stockpile_agg + d_w == pytest.approx(absorbed_water_ssd, abs=1e-9)
        assert m_site > prev_site
        prev_site = m_site


def test_audit_8_optimisation_respects_bounds_and_suitability():
    # Base with 5% SF and max_total_scm_pct = 25% -> FA + GGBS must never exceed 20%
    base = MixDesignInput(
        methodology="high_strength",
        grade="M65",
        cement_type="OPC 53",
        exposure="Severe",
        concrete_type="Reinforced",
        silica_fume_pct=5.0,
        required_slump_mm=100.0,
        admixture_type="Superplasticizer - PCE",
        admixture_dosage_pct=0.8,
        admixture_water_reduction_pct=25.0,
    )
    cfg = OptimisationConfig(
        objective="balanced",
        max_fly_ash_pct=50.0,  # exceeds HSC 30% -> engine returns Verification Required
        max_ggbs_pct=70.0,     # exceeds HSC 50% -> engine returns Verification Required
        max_total_scm_pct=25.0,
        min_admixture_water_reduction_pct=15.0,
        max_admixture_water_reduction_pct=30.0,
    )
    opt = optimise_mix(base, cfg)
    assert opt.infeasible_count > 0
    for c in opt.feasible_candidates:
        assert c.fly_ash_pct <= cfg.max_fly_ash_pct + 1e-6
        assert c.ggbs_pct <= cfg.max_ggbs_pct + 1e-6
        assert c.fly_ash_pct + c.ggbs_pct + base.silica_fume_pct <= cfg.max_total_scm_pct + 1e-6
        assert c.result.code_compliance_status == "Pass"
        assert c.result.material_suitability_status == "Pass"
        assert not c.result.is_experimentally_validated
        assert "laboratory" in c.label.lower()


def test_audit_9_four_tier_status_breakdown_and_reports():
    # Case: Valid math & Code Pass, but Zone IV RCC -> Material Suitability Verification Required
    inp = MixDesignInput(
        grade="M30",
        cement_type="OPC 43",
        exposure="Moderate",
        concrete_type="Reinforced",
        fine_aggregate_zone="Zone IV",
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=0.8,
        admixture_water_reduction_pct=20.0,
        admixture_dry_content_pct=40.0,
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert res.mathematical_validity_status == "Valid"
    assert res.code_compliance_status == "Pass"
    assert res.material_suitability_status == "Verification Required"
    assert not res.is_experimentally_validated

    pdf_bytes = generate_mix_pdf_bytes(res)
    assert pdf_bytes.startswith(b"%PDF")

    xlsx_bytes = generate_excel_bytes(res)
    wb = load_workbook(BytesIO(xlsx_bytes))
    res_sheet_vals = [str(cell.value) for row in wb["Results"].iter_rows() for cell in row if cell.value is not None]
    assert "Code-Limit Checks" in res_sheet_vals
    assert "Material Suitability" in res_sheet_vals

    csv_text = generate_csv_bytes([res]).decode("utf-8")
    assert "Code Limits Status" in csv_text
    assert "Material Suitability Status" in csv_text


def test_audit_14_sqlite_session_isolation(tmp_path: Path):
    db_file = tmp_path / "multi_user.db"
    init_db(db_file)

    res_a = calculate_mix_design(MixDesignInput(project_name="Secret A", mix_name="Mix A", grade="M35"))
    id_a = save_mix(res_a, db_path=db_file, session_id="session_A")
    mat_a = save_material(
        {
            "category": "Cement",
            "name": "Session A Cement",
            "subtype": "OPC 53",
            "specific_gravity": 3.15,
            "unit_price_inr_per_kg": 9.0,
            "carbon_factor_kgco2e_per_kg": 0.9,
        },
        db_path=db_file,
        session_id="session_A",
    )
    save_comparison("Cmp A", [id_a], {}, db_path=db_file, session_id="session_A")

    # Session B cannot list, inspect, rename, duplicate, or delete Session A records
    assert list_mixes(db_path=db_file, session_id="session_B") == []
    assert list_comparisons(db_path=db_file, session_id="session_B") == []
    assert get_mix(id_a, db_path=db_file, session_id="session_B") is None
    assert duplicate_mix(id_a, db_path=db_file, session_id="session_B") is None
    rename_mix(id_a, "Hacked", "HackedMix", db_path=db_file, session_id="session_B")
    delete_mix(id_a, db_path=db_file, session_id="session_B")

    # Session B sees only global default catalog, NOT Session A's custom material, and cannot delete it
    mats_b = list_materials(db_path=db_file, session_id="session_B")
    assert all(m["id"] != mat_a for m in mats_b)
    delete_material(mat_a, db_path=db_file, session_id="session_B")

    # Session A's data remains untouched
    fetched_a = get_mix(id_a, db_path=db_file, session_id="session_A")
    assert fetched_a is not None
    assert fetched_a["project_name"] == "Secret A"
    assert any(m["id"] == mat_a for m in list_materials(db_path=db_file, session_id="session_A"))
