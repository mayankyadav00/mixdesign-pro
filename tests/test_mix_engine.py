"""Core unit tests for strength, water content, aggregates, moisture, cost, carbon, and error handling."""

from __future__ import annotations

import pytest

from engine import MixDesignInput, calculate_mix_design, list_supported_grades, validate_inputs
from engine.aggregates import get_coarse_aggregate_volume_fraction, get_entrapped_air_percent
from engine.moisture import adjust_aggregate_for_moisture
from engine.strength import (
    calculate_sample_std_dev,
    calculate_target_mean_strength,
    get_assumed_std_dev,
    get_x_factor,
)
from engine.water_content import compute_net_mixing_water, get_base_water_content, get_shape_water_reduction


def test_supported_grades_span_m10_to_m80():
    grades = list_supported_grades()
    assert "M10" in grades
    assert "M20" in grades
    assert "M40" in grades
    assert "M80" in grades
    assert len(grades) == 15


def test_target_mean_strength_governing_equations():
    # For M40: S = 5.0 (Table 2 Good), X = 6.5 (Table 1) -> max(40+8.25, 40+6.5) = 48.25
    x_val, _ = get_x_factor(40.0)
    s_val, _ = get_assumed_std_dev(40.0, "Good")
    assert x_val == 6.5
    assert s_val == 5.0
    t_wc, t_cube, gov = calculate_target_mean_strength(40.0, s_val, x_val)
    assert t_wc == pytest.approx(48.25, abs=1e-6)
    assert t_cube is None
    assert "1.65*S" in gov

    # Low site std dev where X governs: S = 2.0 on M40 -> 40+3.3=43.3 vs 40+6.5=46.5
    t_wc_low, _, gov_low = calculate_target_mean_strength(40.0, 2.0, x_val)
    assert t_wc_low == pytest.approx(46.5, abs=1e-6)
    assert "X" in gov_low

    # Fair site control adds 1.0 MPa to S per IS 10262:2019 Table 2 Note 1
    s_fair, _ = get_assumed_std_dev(40.0, "Fair")
    assert s_fair == 6.0


def test_site_sample_std_dev_requires_30_results():
    with pytest.raises(ValueError, match="30"):
        calculate_sample_std_dev([42.0] * 29)
    s_val, _ = calculate_sample_std_dev([42.0 + (i % 5) for i in range(30)])
    assert s_val > 0.0


def test_water_content_corrections_shape_slump_admixture():
    base_20, _, _ = get_base_water_content(20.0, "ordinary_standard")
    assert base_20 == 186.0

    # IS 10262:2019 Cl. 5.3: Sub-angular=-10, Gravel with some crushed=-15, Rounded=-20 kg/m3
    shape_red, _, _ = get_shape_water_reduction("Rounded gravel", 20.0, "ordinary_standard")
    assert shape_red == 20.0

    # Annex B style: 186 base, 0 shape, 120 mm slump (+8.4%), 23% SP reduction
    _, after_slump, net_water = compute_net_mixing_water(
        base_water_50mm=186.0,
        shape_reduction_kg=0.0,
        target_slump_mm=120.0,
        admixture_water_reduction_pct=23.0,
        round_bis_style=True,
    )
    assert after_slump == pytest.approx(201.62, abs=0.02)
    assert net_water == 155.0

    # Verify slump < 50 mm gives negative adjustment (25 mm -> -3%)
    w_shape, after_slump_low, net_low = compute_net_mixing_water(
        base_water_50mm=186.0,
        shape_reduction_kg=15.0,
        target_slump_mm=25.0,
        admixture_water_reduction_pct=0.0,
        round_bis_style=False,
    )
    assert w_shape == pytest.approx(171.0, abs=1e-4)
    assert after_slump_low == pytest.approx(171.0 * 0.97, abs=1e-4)
    assert net_low == pytest.approx(after_slump_low, abs=1e-2)


def test_aggregate_proportion_and_wc_adjustment():
    air_pct, _, _ = get_entrapped_air_percent(20.0, "ordinary_standard")
    assert air_pct == 1.0

    # w/c = 0.36 -> delta = 0.14 -> +0.028 adjustment to 0.62 = 0.648; 10% pump reduction = 0.5832
    ref, adj_wc, final_ca, _, _ = get_coarse_aggregate_volume_fraction(
        msa_mm=20.0,
        fine_zone="Zone II",
        w_cm=0.36,
        methodology="ordinary_standard",
        is_pumpable=True,
        pumpable_ca_reduction_pct=10.0,
    )
    assert ref == pytest.approx(0.62, abs=1e-6)
    assert adj_wc == pytest.approx(0.648, abs=1e-6)
    assert final_ca == pytest.approx(0.648 * 0.9, abs=1e-4)


def test_moisture_and_absorption_corrections():
    # Dry aggregate (0% moisture, 1% / 0.5% absorption) -> adds water
    fa_dry, fa_dw, fa_state = adjust_aggregate_for_moisture(648.0, 1.0, 0.0, round_mass=True)
    ca_dry, ca_dw, ca_state = adjust_aggregate_for_moisture(1234.0, 0.5, 0.0, round_mass=True)
    assert fa_state == "Dry"
    assert ca_state == "Dry"
    assert fa_dry == 642.0
    assert ca_dry == 1228.0
    assert 148.0 + fa_dw + ca_dw == 160.0

    # Wet aggregate under mathematically consistent oven-dry basis (default) vs BIS Annex B SSD shortcut
    fa_wet_od, fa_dw_od, fa_wstate_od = adjust_aggregate_for_moisture(719.0, 1.0, 5.0, round_mass=True)
    ca_wet_od, ca_dw_od, ca_wstate_od = adjust_aggregate_for_moisture(1069.0, 0.5, 2.0, round_mass=True)
    assert "Wet" in fa_wstate_od
    assert "Wet" in ca_wstate_od
    assert fa_wet_od == 747.0
    assert ca_wet_od == 1085.0
    assert 155.0 + fa_dw_od + ca_dw_od == 111.0

    # Explicit BIS Annex B-11 SSD wet shortcut reproduction
    fa_wet, fa_dw_w, fa_wstate = adjust_aggregate_for_moisture(
        719.0, 1.0, 5.0, round_mass=True, moisture_basis="bis_annex_b_ssd"
    )
    ca_wet, ca_dw_w, ca_wstate = adjust_aggregate_for_moisture(
        1069.0, 0.5, 2.0, round_mass=True, moisture_basis="bis_annex_b_ssd"
    )
    assert "Wet" in fa_wstate
    assert "Wet" in ca_wstate
    assert fa_wet == 748.0
    assert ca_wet == 1085.0
    assert 155.0 + fa_dw_w + ca_dw_w == 110.0


def test_volume_balance_cost_and_carbon_consistency():
    inp = MixDesignInput(
        grade="M30",
        cement_type="OPC 43",
        exposure="Moderate",
        concrete_type="Reinforced",
        msa_mm=20.0,
        fine_aggregate_zone="Zone II",
        required_slump_mm=75.0,
        fly_ash_pct=20.0,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=0.8,
        admixture_water_reduction_pct=20.0,
        price_cement_per_kg=8.0,
        price_fly_ash_per_kg=2.0,
        price_fine_aggregate_per_kg=1.2,
        price_coarse_aggregate_per_kg=0.9,
        price_water_per_kg=0.05,
        price_admixture_per_kg=120.0,
        carbon_cement_per_kg=0.85,
        carbon_fly_ash_per_kg=0.02,
        carbon_fine_aggregate_per_kg=0.005,
        carbon_coarse_aggregate_per_kg=0.005,
        carbon_water_per_kg=0.0003,
        carbon_admixture_per_kg=1.5,
    )
    res = calculate_mix_design(inp)
    assert res.is_valid
    assert abs(res.volume_balance_error_m3) < 0.005

    expected_cost = (
        res.cement_kg_m3 * 8.0
        + res.fly_ash_kg_m3 * 2.0
        + res.water_net_ssd_kg_m3 * 0.05
        + res.fine_aggregate_ssd_kg_m3 * 1.2
        + res.coarse_aggregate_ssd_kg_m3 * 0.9
        + res.admixture_kg_m3 * 120.0
    )
    assert res.total_cost_inr_per_m3 == pytest.approx(expected_cost, abs=0.5)

    expected_carbon = (
        res.cement_kg_m3 * 0.85
        + res.fly_ash_kg_m3 * 0.02
        + res.water_net_ssd_kg_m3 * 0.0003
        + res.fine_aggregate_ssd_kg_m3 * 0.005
        + res.coarse_aggregate_ssd_kg_m3 * 0.005
        + res.admixture_kg_m3 * 1.5
    )
    assert res.total_carbon_kgco2e_per_m3 == pytest.approx(expected_carbon, abs=0.5)


def test_invalid_inputs_rejected():
    bad = MixDesignInput(
        grade="M999",
        cement_sg=-1.0,
        fly_ash_pct=60.0,
        ggbs_pct=40.0,
        required_slump_mm=500.0,
        std_dev_mode="site_records",
        sample_strengths_mpa=[30.0] * 10,
    )
    errs = validate_inputs(bad)
    assert len(errs) >= 5
    res = calculate_mix_design(bad)
    assert not res.is_valid
    assert len(res.validation_errors) >= 5
