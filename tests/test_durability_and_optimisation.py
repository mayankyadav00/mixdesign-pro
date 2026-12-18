"""Tests for durability compliance states (Pass/Fail/Verification Required) and SciPy optimisation."""

from __future__ import annotations

from engine import MixDesignInput, OptimisationConfig, calculate_mix_design, optimise_mix


def test_durability_fails_for_insufficient_grade_or_sulphate_incompatibility():
    # M20 in Severe RCC violates IS 456 Table 5 min grade M30
    bad_grade = MixDesignInput(
        grade="M20",
        exposure="Severe",
        concrete_type="Reinforced",
        cement_type="OPC 43",
    )
    res_grade = calculate_mix_design(bad_grade)
    assert res_grade.durability is not None
    assert not res_grade.durability.is_compliant
    assert res_grade.durability.overall_status == "Fail"
    failed_names = [c.check_name for c in res_grade.durability.checks if c.status == "Fail"]
    assert any("Minimum Concrete Grade" in n for n in failed_names)

    # Sulphate class 4 with OPC fails cement compatibility check
    bad_sulphate = MixDesignInput(
        grade="M40",
        exposure="Very severe",
        concrete_type="Reinforced",
        cement_type="OPC 43",
        sulphate_class=4,
    )
    res_sul = calculate_mix_design(bad_sulphate)
    assert res_sul.durability is not None
    assert res_sul.durability.overall_status == "Fail"


def test_durability_verification_required_states():
    # Excess OPC > 450 kg/m3 triggers Verification Required per IS 456 Cl. 8.2.4.2
    excess_opc = MixDesignInput(
        grade="M55",
        exposure="Extreme",
        concrete_type="Reinforced",
        cement_type="OPC 53",
        required_slump_mm=150.0,
        admixture_type="None",
        admixture_dosage_pct=0.0,
        admixture_water_reduction_pct=0.0,
    )
    res_opc = calculate_mix_design(excess_opc)
    assert res_opc.durability is not None
    assert res_opc.cement_kg_m3 > 450.0
    assert res_opc.durability.overall_status == "Verification Required"

    # Zone IV sand in RCC -> Verification Required
    z4 = MixDesignInput(
        grade="M30",
        exposure="Moderate",
        concrete_type="Reinforced",
        fine_aggregate_zone="Zone IV",
    )
    res_z4 = calculate_mix_design(z4)
    assert res_z4.durability is not None
    assert res_z4.durability.overall_status == "Verification Required"
    assert not res_z4.durability.is_compliant

    # Manual w/c override -> Verification Required
    manual_wc = MixDesignInput(
        grade="M30",
        exposure="Moderate",
        concrete_type="Reinforced",
        manual_w_c_override=0.42,
    )
    res_m = calculate_mix_design(manual_wc)
    assert res_m.durability is not None
    assert res_m.durability.overall_status == "Verification Required"

    # Admixture > 2.0% SP cap -> Verification Required
    high_adm = MixDesignInput(
        grade="M30",
        exposure="Moderate",
        concrete_type="Reinforced",
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=2.5,
    )
    res_adm = calculate_mix_design(high_adm)
    assert res_adm.durability is not None
    assert res_adm.durability.overall_status == "Verification Required"


def test_optimisation_modes_and_pareto_constraints():
    base = MixDesignInput(
        grade="M40",
        cement_type="OPC 43",
        exposure="Severe",
        concrete_type="Reinforced",
        required_slump_mm=100.0,
        admixture_type="Superplasticizer - Normal",
        admixture_dosage_pct=1.0,
        admixture_water_reduction_pct=20.0,
        price_cement_per_kg=8.0,
        price_fly_ash_per_kg=2.0,
        price_ggbs_per_kg=3.5,
        carbon_cement_per_kg=0.85,
        carbon_fly_ash_per_kg=0.02,
        carbon_ggbs_per_kg=0.08,
    )

    for mode in ("min_cost", "min_carbon", "balanced"):
        cfg = OptimisationConfig(
            objective=mode,
            max_fly_ash_pct=35.0,
            max_ggbs_pct=50.0,
            max_total_scm_pct=55.0,
            min_admixture_water_reduction_pct=10.0,
            max_admixture_water_reduction_pct=28.0,
            allow_cementitious_increase_pct_max=10.0,
        )
        opt = optimise_mix(base, cfg)
        assert opt.recommended_candidate is not None
        assert len(opt.feasible_candidates) > 0
        assert len(opt.pareto_frontier) > 0
        for c in opt.feasible_candidates:
            assert c.is_feasible
            assert c.fly_ash_pct + c.ggbs_pct <= 55.0 + 1e-6
            assert c.result.durability is not None and c.result.durability.is_compliant
        assert opt.recommended_candidate.cost_inr_per_m3 <= opt.baseline.total_cost_inr_per_m3
        assert opt.recommended_candidate.carbon_kgco2e_per_m3 <= opt.baseline.total_carbon_kgco2e_per_m3
