"""Benchmark validation tests against IS 10262:2019 Annexes A-F and manual M20-M50 test cases."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine import MixDesignInput, calculate_mix_design

VALIDATION_PATH = Path(__file__).resolve().parent.parent / "data" / "engineering" / "validation_cases.json"


def _load_cases() -> dict[str, dict]:
    with VALIDATION_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return {c["case_id"]: c for c in data["validation_cases"]}


def test_annex_a_m40_ppc_bis_reproduction_and_digitized_tolerance():
    case = _load_cases()["IS10262_2019_ANNEX_A"]
    exp = case["expected_ssd_proportions_kg_m3"]
    exp_site = case["expected_site_adjusted_proportions_dry_kg_m3"]

    # 1. With BIS visually read w/c = 0.36 (note BIS rounded 148/0.36 = 411.11 up to 412, whereas std round gives 411)
    inp_exact = MixDesignInput(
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
    )
    res_exact = calculate_mix_design(inp_exact)
    assert res_exact.is_valid
    assert res_exact.target_mean_strength_mpa == pytest.approx(48.25, abs=0.01)
    assert abs(res_exact.cement_kg_m3 - exp["cement"]) <= 1.0
    assert res_exact.water_net_ssd_kg_m3 == exp["water_net_mixing"]
    assert abs(res_exact.fine_aggregate_ssd_kg_m3 - exp["fine_aggregate_ssd"]) <= 2.0
    assert abs(res_exact.coarse_aggregate_ssd_kg_m3 - exp["coarse_aggregate_ssd"]) <= 2.0
    assert abs(res_exact.admixture_kg_m3 - exp["chemical_admixture"]) <= 0.05
    assert res_exact.water_to_add_site_kg_m3 == exp_site["water_to_be_added"]
    assert abs(res_exact.fine_aggregate_site_kg_m3 - exp_site["fine_aggregate_dry"]) <= 2.0
    assert abs(res_exact.coarse_aggregate_site_kg_m3 - exp_site["coarse_aggregate_dry"]) <= 2.0

    # 2. Pure digitized Fig. 1 run (w/c ~ 0.352 vs BIS visual 0.36) within documented digitizing tolerance
    inp_auto = MixDesignInput(**{**inp_exact.to_dict(), "manual_w_c_override": None})
    res_auto = calculate_mix_design(inp_auto)
    assert res_auto.is_valid
    assert abs(res_auto.strength_based_w_c - 0.36) <= 0.01
    assert abs(res_auto.cement_kg_m3 - exp["cement"]) <= 15


def test_annex_b_m40_fly_ash_pumpable_wet():
    case = _load_cases()["IS10262_2019_ANNEX_B"]
    exp = case["expected_ssd_proportions_kg_m3"]
    exp_wet = case["expected_site_adjusted_proportions_wet_kg_m3"]

    inp = MixDesignInput(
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
        site_control="Good",
        coarse_aggregate_shape="Angular",
        coarse_aggregate_sg=2.74,
        coarse_aggregate_absorption_pct=0.5,
        coarse_aggregate_moisture_pct=2.0,
        fine_aggregate_zone="Zone II",
        fine_aggregate_sg=2.65,
        fine_aggregate_absorption_pct=1.0,
        fine_aggregate_moisture_pct=5.0,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=1.0,
        admixture_sg=1.145,
        admixture_water_reduction_pct=23.0,
        manual_w_c_override=0.36,
        round_intermediate_bis_style=True,
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert res.cement_kg_m3 == exp["cement"]
    assert res.fly_ash_kg_m3 == exp["fly_ash"]
    assert res.water_net_ssd_kg_m3 == exp["water_net_mixing"]
    # BIS rounded 0.5891 CA fraction visually to 0.59, giving +/-2 kg difference on aggregates
    assert abs(res.fine_aggregate_ssd_kg_m3 - exp["fine_aggregate_ssd"]) <= 3.0
    assert abs(res.coarse_aggregate_ssd_kg_m3 - exp["coarse_aggregate_ssd"]) <= 3.0
    assert res.water_to_add_site_kg_m3 == exp_wet["water_to_be_added"]
    assert abs(res.fine_aggregate_site_kg_m3 - exp_wet["fine_aggregate_wet"]) <= 3.0
    assert abs(res.coarse_aggregate_site_kg_m3 - exp_wet["coarse_aggregate_wet"]) <= 3.0


def test_annex_c_m40_ggbs_pumpable():
    case = _load_cases()["IS10262_2019_ANNEX_C"]
    exp = case["expected_ssd_proportions_kg_m3"]
    inp = MixDesignInput(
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
        site_control="Good",
        coarse_aggregate_sg=2.74,
        fine_aggregate_zone="Zone II",
        fine_aggregate_sg=2.65,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=1.0,
        admixture_sg=1.145,
        admixture_water_reduction_pct=23.0,
        manual_w_c_override=0.36,
        round_intermediate_bis_style=True,
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert res.cement_kg_m3 == exp["cement"]
    assert res.ggbs_kg_m3 == exp["ggbs"]
    assert res.water_net_ssd_kg_m3 == exp["water_net_mixing"]
    # BIS visually rounded 0.5832 CA fraction to 0.58, giving ~6 kg difference on CA/FA
    assert abs(res.fine_aggregate_ssd_kg_m3 - exp["fine_aggregate_ssd"]) <= 7.0
    assert abs(res.coarse_aggregate_ssd_kg_m3 - exp["coarse_aggregate_ssd"]) <= 7.0


def test_annex_d_m70_hsc_fly_ash_silica_fume():
    case = _load_cases()["IS10262_2019_ANNEX_D"]
    exp = case["expected_ssd_proportions_kg_m3"]
    inp = MixDesignInput(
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
        site_control="Good",
        coarse_aggregate_sg=2.74,
        fine_aggregate_zone="Zone II",
        fine_aggregate_sg=2.65,
        admixture_type="Superplasticizer - PCE",
        admixture_dosage_pct=0.5,
        admixture_sg=1.08,
        admixture_water_reduction_pct=30.0,
        hsc_table8_interpolation="step_up",
        round_intermediate_bis_style=True,
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert res.target_mean_strength_mpa == pytest.approx(79.9, abs=0.01)
    assert abs(res.cement_kg_m3 - exp["cement"]) <= 1.0
    assert abs(res.fly_ash_kg_m3 - exp["fly_ash"]) <= 1.0
    assert abs(res.silica_fume_kg_m3 - exp["silica_fume"]) <= 0.5
    assert res.water_net_ssd_kg_m3 == exp["water"]
    assert abs(res.fine_aggregate_ssd_kg_m3 - exp["fine_aggregate"]) <= 4.0
    assert abs(res.coarse_aggregate_ssd_kg_m3 - exp["coarse_aggregate"]) <= 4.0


def test_annex_e_m30_scc_fly_ash():
    case = _load_cases()["IS10262_2019_ANNEX_E"]
    exp = case["expected_ssd_proportions_kg_m3"]
    inp = MixDesignInput(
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
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert res.cement_kg_m3 == exp["cement"]
    assert res.fly_ash_kg_m3 == exp["fly_ash"]
    assert res.water_net_ssd_kg_m3 == exp["water_net_mixing"]
    assert abs(res.fine_aggregate_ssd_kg_m3 - exp["fine_aggregate_ssd"]) <= 3.0
    assert abs(res.coarse_aggregate_ssd_kg_m3 - exp["coarse_aggregate_ssd"]) <= 3.0
    assert res.scc_water_powder_vol_ratio == pytest.approx(exp["water_powder_ratio_by_volume"], abs=0.03)


def test_annex_f_m15_mass_concrete():
    case = _load_cases()["IS10262_2019_ANNEX_F"]
    exp = case["expected_ssd_proportions_kg_m3"]
    inp = MixDesignInput(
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
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert res.target_mean_strength_mpa == pytest.approx(20.77, abs=0.05)
    assert res.cube_wet_sieved_target_mpa == pytest.approx(26.0, abs=0.05)
    assert res.durability_max_w_c == pytest.approx(0.60, abs=1e-6)
    assert res.cement_kg_m3 == exp["cement"]
    assert res.fly_ash_kg_m3 == exp["fly_ash"]
    assert res.water_net_ssd_kg_m3 == exp["water_net_mixing"]
    assert abs(res.fine_aggregate_ssd_kg_m3 - exp["fine_aggregate_ssd"]) <= 3.0
    assert abs(res.coarse_aggregate_ssd_kg_m3 - exp["coarse_aggregate_ssd"]) <= 3.0
    assert res.mass_mortar_content_m3 == pytest.approx(0.375, abs=0.01)


@pytest.mark.parametrize(
    ("grade", "exposure", "expected_target", "min_cement_20mm", "max_wc", "fly_ash_pct"),
    [
        ("M20", "Mild", 26.60, 300.0, 0.55, 0.0),
        ("M25", "Moderate", 31.60, 300.0, 0.50, 0.0),
        ("M30", "Severe", 38.25, 320.0, 0.45, 0.0),
        ("M40", "Very severe", 48.25, 340.0, 0.45, 0.0),
        ("M50", "Extreme", 58.25, 360.0, 0.40, 25.0),
    ],
)
def test_manual_verifiable_m20_to_m50_cases(grade, exposure, expected_target, min_cement_20mm, max_wc, fly_ash_pct):
    inp = MixDesignInput(
        methodology="ordinary_standard",
        grade=grade,
        cement_type="OPC 43",
        exposure=exposure,
        concrete_type="Reinforced",
        msa_mm=20.0,
        fine_aggregate_zone="Zone II",
        required_slump_mm=75.0,
        fly_ash_pct=fly_ash_pct,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=0.8,
        admixture_water_reduction_pct=20.0,
        admixture_dry_content_pct=40.0,
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert res.target_mean_strength_mpa == pytest.approx(expected_target, abs=0.05)
    assert res.final_w_cm <= max_wc + 1e-9
    assert res.total_cementitious_kg_m3 >= min_cement_20mm
    assert abs(res.volume_balance_error_m3) < 0.005
    assert res.durability is not None
    assert res.durability.is_compliant
