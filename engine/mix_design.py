"""Core IS 10262:2019 & IS 456:2000 concrete mix proportioning engine (UI-independent)."""

from __future__ import annotations

import math
from typing import Optional

from engine.aggregates import (
    check_mass_concrete_mortar_content,
    get_coarse_aggregate_volume_fraction,
    get_entrapped_air_percent,
)
from engine.cost import calculate_mix_cost
from engine.durability import evaluate_durability, get_exposure_limits
from engine.models import CalculationStep, MixDesignInput, MixDesignResult
from engine.moisture import adjust_aggregate_for_moisture
from engine.strength import (
    calculate_sample_std_dev,
    calculate_target_mean_strength,
    get_assumed_std_dev,
    get_grade_characteristic_strength,
    get_x_factor,
    interpolate_wc_from_fig1,
    select_fig1_curve_key,
    select_wc_from_hsc_table8,
)
from engine.sustainability import calculate_embodied_carbon
from engine.water_content import (
    compute_net_mixing_water,
    get_base_water_content,
    get_shape_water_reduction,
)


def validate_inputs(inputs: MixDesignInput) -> list[str]:
    """Validate numerical finiteness, physical bounds, and cross-field engineering consistency."""
    errors: list[str] = []

    numeric_checks: list[tuple[str, float | int | None, bool]] = [
        ("f_ck_mpa", inputs.f_ck_mpa, True),
        ("cement_sg", inputs.cement_sg, False),
        ("coarse_aggregate_sg", inputs.coarse_aggregate_sg, False),
        ("fine_aggregate_sg", inputs.fine_aggregate_sg, False),
        ("coarse_aggregate_absorption_pct", inputs.coarse_aggregate_absorption_pct, False),
        ("coarse_aggregate_moisture_pct", inputs.coarse_aggregate_moisture_pct, False),
        ("fine_aggregate_absorption_pct", inputs.fine_aggregate_absorption_pct, False),
        ("fine_aggregate_moisture_pct", inputs.fine_aggregate_moisture_pct, False),
        ("msa_mm", inputs.msa_mm, False),
        ("cement_28d_strength_mpa", inputs.cement_28d_strength_mpa, True),
        ("required_slump_mm", inputs.required_slump_mm, False),
        ("pumpable_ca_reduction_pct", inputs.pumpable_ca_reduction_pct, True),
        ("admixture_dosage_pct", inputs.admixture_dosage_pct, False),
        ("admixture_sg", inputs.admixture_sg, False),
        ("admixture_water_reduction_pct", inputs.admixture_water_reduction_pct, False),
        ("admixture_dry_content_pct", inputs.admixture_dry_content_pct, True),
        ("fly_ash_pct", inputs.fly_ash_pct, False),
        ("fly_ash_sg", inputs.fly_ash_sg, False),
        ("ggbs_pct", inputs.ggbs_pct, False),
        ("ggbs_sg", inputs.ggbs_sg, False),
        ("silica_fume_pct", inputs.silica_fume_pct, False),
        ("silica_fume_sg", inputs.silica_fume_sg, False),
        ("cementitious_increase_pct", inputs.cementitious_increase_pct, False),
        ("entrapped_air_pct", inputs.entrapped_air_pct, True),
        ("manual_w_c_override", inputs.manual_w_c_override, True),
        ("site_std_dev_mpa", inputs.site_std_dev_mpa, True),
        ("scc_initial_water_kg_m3", inputs.scc_initial_water_kg_m3, False),
        ("scc_powder_content_kg_m3", inputs.scc_powder_content_kg_m3, False),
        ("scc_fa_fines_lt_0_125mm_pct", inputs.scc_fa_fines_lt_0_125mm_pct, False),
        ("price_cement_per_kg", inputs.price_cement_per_kg, False),
        ("price_fly_ash_per_kg", inputs.price_fly_ash_per_kg, False),
        ("price_ggbs_per_kg", inputs.price_ggbs_per_kg, False),
        ("price_silica_fume_per_kg", inputs.price_silica_fume_per_kg, False),
        ("price_fine_aggregate_per_kg", inputs.price_fine_aggregate_per_kg, False),
        ("price_coarse_aggregate_per_kg", inputs.price_coarse_aggregate_per_kg, False),
        ("price_water_per_kg", inputs.price_water_per_kg, False),
        ("price_admixture_per_kg", inputs.price_admixture_per_kg, False),
        ("carbon_cement_per_kg", inputs.carbon_cement_per_kg, False),
        ("carbon_fly_ash_per_kg", inputs.carbon_fly_ash_per_kg, False),
        ("carbon_ggbs_per_kg", inputs.carbon_ggbs_per_kg, False),
        ("carbon_silica_fume_per_kg", inputs.carbon_silica_fume_per_kg, False),
        ("carbon_fine_aggregate_per_kg", inputs.carbon_fine_aggregate_per_kg, False),
        ("carbon_coarse_aggregate_per_kg", inputs.carbon_coarse_aggregate_per_kg, False),
        ("carbon_water_per_kg", inputs.carbon_water_per_kg, False),
        ("carbon_admixture_per_kg", inputs.carbon_admixture_per_kg, False),
    ]
    for fname, val, optional in numeric_checks:
        if val is None and optional:
            continue
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
            errors.append(f"Input '{fname}' must be a finite numeric value.")

    if errors:
        return errors

    f_ck = inputs.f_ck_mpa if inputs.f_ck_mpa is not None else get_grade_characteristic_strength(inputs.grade)
    if f_ck is None or f_ck <= 0:
        errors.append(f"Unsupported or invalid concrete grade '{inputs.grade}'.")

    if inputs.cement_sg <= 0 or inputs.coarse_aggregate_sg <= 0 or inputs.fine_aggregate_sg <= 0:
        errors.append("Specific gravities of cement and aggregates must be strictly positive.")
    if inputs.fly_ash_pct > 0 and inputs.fly_ash_sg <= 0:
        errors.append("Fly ash specific gravity must be positive when fly ash is used.")
    if inputs.ggbs_pct > 0 and inputs.ggbs_sg <= 0:
        errors.append("GGBS specific gravity must be positive when GGBS is used.")
    if inputs.silica_fume_pct > 0 and inputs.silica_fume_sg <= 0:
        errors.append("Silica fume specific gravity must be positive when silica fume is used.")
    if inputs.admixture_type != "None" and inputs.admixture_sg <= 0:
        errors.append("Chemical admixture specific gravity must be positive.")

    total_scm = inputs.fly_ash_pct + inputs.ggbs_pct + inputs.silica_fume_pct
    if inputs.fly_ash_pct < 0 or inputs.ggbs_pct < 0 or inputs.silica_fume_pct < 0:
        errors.append("SCM replacement percentages cannot be negative.")
    if total_scm >= 95.0:
        errors.append("Total SCM replacement cannot be >= 95% of total cementitious mass.")
    if not (0.0 <= inputs.cementitious_increase_pct <= 100.0):
        errors.append("Cementitious increase percentage must be between 0% and 100%.")

    # Cross-field admixture checks
    if inputs.admixture_dosage_pct < 0 or inputs.admixture_water_reduction_pct < 0:
        errors.append("Admixture dosage and water reduction percentage cannot be negative.")
    if inputs.admixture_dosage_pct > 25.0:
        errors.append("Admixture dosage > 25% of cementitious mass is physically unrealistic.")
    if inputs.admixture_water_reduction_pct > 60.0:
        errors.append("Admixture water reduction > 60% is physically unrealistic without verification.")
    if inputs.admixture_dry_content_pct is not None and not (0.0 < inputs.admixture_dry_content_pct <= 100.0):
        errors.append("Admixture dry solid content percentage must satisfy 0 < dry_content <= 100.")
    if inputs.admixture_type == "None":
        if (
            inputs.admixture_dosage_pct > 0.0
            or inputs.admixture_water_reduction_pct > 0.0
            or inputs.admixture_dry_content_pct is not None
        ):
            errors.append(
                "Cross-field error: admixture_type is 'None', so admixture dosage, water reduction, and dry content must be zero/unset."
            )
    else:
        if inputs.admixture_dosage_pct <= 0.0 and inputs.admixture_water_reduction_pct > 0.0:
            errors.append(
                "Cross-field error: zero admixture dosage cannot produce nonzero admixture water reduction."
            )

    if inputs.required_slump_mm < 0 or inputs.required_slump_mm > 300:
        errors.append("Required slump must be between 0 and 300 mm (use SCC mode for self-compacting concrete).")
    if inputs.pumpable_ca_reduction_pct is not None and not (0.0 <= inputs.pumpable_ca_reduction_pct < 100.0):
        errors.append("Pumpable coarse aggregate reduction percentage must be in [0%, 100%).")
    if not (0.0 <= inputs.coarse_aggregate_absorption_pct < 50.0) or not (0.0 <= inputs.fine_aggregate_absorption_pct < 50.0):
        errors.append("Aggregate water absorption must be in [0%, 50%).")
    if not (0.0 <= inputs.coarse_aggregate_moisture_pct < 50.0) or not (0.0 <= inputs.fine_aggregate_moisture_pct < 50.0):
        errors.append("Aggregate moisture content must be in [0%, 50%).")
    if inputs.aggregate_moisture_basis not in ("oven_dry", "bis_annex_b_ssd"):
        errors.append("aggregate_moisture_basis must be 'oven_dry' or 'bis_annex_b_ssd'.")

    if inputs.entrapped_air_pct is not None and not (0.0 <= inputs.entrapped_air_pct < 30.0):
        errors.append("Entrapped/entrained air content must be in [0%, 30%).")

    if inputs.sulphate_class is not None and (
        isinstance(inputs.sulphate_class, bool) or inputs.sulphate_class not in (1, 2, 3, 4, 5)
    ):
        errors.append("Sulphate exposure class must be None or integer 1 through 5 per IS 456 Table 4.")

    # Non-negative unit prices and carbon factors
    price_fields = {
        "price_cement_per_kg": inputs.price_cement_per_kg,
        "price_fly_ash_per_kg": inputs.price_fly_ash_per_kg,
        "price_ggbs_per_kg": inputs.price_ggbs_per_kg,
        "price_silica_fume_per_kg": inputs.price_silica_fume_per_kg,
        "price_fine_aggregate_per_kg": inputs.price_fine_aggregate_per_kg,
        "price_coarse_aggregate_per_kg": inputs.price_coarse_aggregate_per_kg,
        "price_water_per_kg": inputs.price_water_per_kg,
        "price_admixture_per_kg": inputs.price_admixture_per_kg,
    }
    for p_name, p_val in price_fields.items():
        if p_val < 0.0:
            errors.append(f"Material price '{p_name}' ({p_val:g}) cannot be negative.")

    carbon_fields = {
        "carbon_cement_per_kg": inputs.carbon_cement_per_kg,
        "carbon_fly_ash_per_kg": inputs.carbon_fly_ash_per_kg,
        "carbon_ggbs_per_kg": inputs.carbon_ggbs_per_kg,
        "carbon_silica_fume_per_kg": inputs.carbon_silica_fume_per_kg,
        "carbon_fine_aggregate_per_kg": inputs.carbon_fine_aggregate_per_kg,
        "carbon_coarse_aggregate_per_kg": inputs.carbon_coarse_aggregate_per_kg,
        "carbon_water_per_kg": inputs.carbon_water_per_kg,
        "carbon_admixture_per_kg": inputs.carbon_admixture_per_kg,
    }
    for c_name, c_val in carbon_fields.items():
        if c_val < 0.0:
            errors.append(f"Carbon emission factor '{c_name}' ({c_val:g}) cannot be negative.")

    if inputs.std_dev_mode == "site_records":
        has_sd = inputs.site_std_dev_mpa is not None and inputs.site_std_dev_mpa > 0
        has_samples = inputs.sample_strengths_mpa is not None and len(inputs.sample_strengths_mpa) >= 30
        if inputs.sample_strengths_mpa is not None:
            bad_samples = [
                s for s in inputs.sample_strengths_mpa
                if not isinstance(s, (int, float)) or isinstance(s, bool) or not math.isfinite(float(s)) or float(s) <= 0.0
            ]
            if bad_samples:
                errors.append("All site strength sample values must be finite and strictly positive (N/mm2).")
        if not has_sd and not has_samples:
            errors.append(
                "Site records mode requires either a positive site standard deviation or >= 30 test samples."
            )

    if inputs.manual_w_c_override is not None and not (0.15 <= inputs.manual_w_c_override <= 0.85):
        errors.append("Manual w/c override must be within 0.15 to 0.85.")

    if inputs.methodology == "scc":
        if not (50.0 <= inputs.scc_initial_water_kg_m3 <= 250.0):
            errors.append("SCC initial water content must be reasonable (50 to 250 kg/m3).")
        if not (200.0 <= inputs.scc_powder_content_kg_m3 <= 800.0):
            errors.append("SCC powder content must be between 200 and 800 kg/m3.")
        if not (0.5 <= inputs.scc_fa_fines_lt_0_125mm_pct <= 50.0):
            errors.append("Fine aggregate <0.125 mm percentage for SCC must be between 0.5% and 50%.")

    return errors


def calculate_mix_design(inputs: MixDesignInput) -> MixDesignResult:
    """Execute the full IS 10262:2019 & IS 456:2000 concrete mix proportioning workflow."""
    errors = validate_inputs(inputs)
    if errors:
        return MixDesignResult(
            inputs=inputs,
            is_valid=False,
            mathematical_validity_status="Invalid",
            code_compliance_status="Verification Required",
            material_suitability_status="Verification Required",
            validation_errors=errors,
        )

    steps: list[CalculationStep] = []
    verification_flags: list[str] = []
    assumptions: list[str] = ["Specific gravity of mixing water assumed G_w = 1.0."]

    # Step 1: Characteristic Strength f_ck
    f_ck = float(
        inputs.f_ck_mpa
        if inputs.f_ck_mpa is not None
        else (get_grade_characteristic_strength(inputs.grade) or 0.0)
    )
    if f_ck > 55.0:
        assumptions.append(
            "Concrete > M55: Structural design parameters in IS 456:2000 Table 2 Note 2 may require specialized literature."
        )

    # Step 2: Standard Deviation S & Grade Factor X
    if inputs.std_dev_mode == "site_records":
        if inputs.sample_strengths_mpa and len(inputs.sample_strengths_mpa) >= 30:
            std_dev_s, sd_ref = calculate_sample_std_dev(inputs.sample_strengths_mpa)
        else:
            std_dev_s = float(inputs.site_std_dev_mpa or 0.0)
            sd_ref = "User-supplied site standard deviation (IS 10262:2019 Cl. 4.2.1.1, PDF p. 4)"
    else:
        std_dev_s, sd_ref = get_assumed_std_dev(f_ck, inputs.site_control)

    x_factor, x_ref = get_x_factor(f_ck)

    steps.append(
        CalculationStep(
            step_number=1,
            title="Standard Deviation (S) & Margin Factor (X)",
            formula="S from Table 2 / site records; X from Table 1",
            substituted=f"Grade = {inputs.grade} (f_ck = {f_ck:g} N/mm2), Control = {inputs.site_control}",
            result_display=f"S = {std_dev_s:.2f} N/mm2, X = {x_factor:.1f} N/mm2",
            units="N/mm2",
            code_reference=f"{sd_ref}; {x_ref}",
            rule_classification="code_guideline",
        )
    )

    # Step 3: Target Mean Compressive Strength f'_ck
    f_ck_prime, cube_wet_target, gov_eq = calculate_target_mean_strength(
        f_ck, std_dev_s, x_factor, inputs.methodology, inputs.msa_mm
    )
    eq1 = f_ck + 1.65 * std_dev_s
    eq2 = f_ck + x_factor
    step2_notes = ""
    if cube_wet_target is not None:
        step2_notes = (
            f"Mass concrete wet-sieved 150 mm cube target = {cube_wet_target:.2f} N/mm2 "
            "(NOT used for w/c selection per Cl. 9.2 & 9.5)."
        )
    steps.append(
        CalculationStep(
            step_number=2,
            title="Target Mean Compressive Strength (f'_ck)",
            formula="f'_ck = max(f_ck + 1.65*S, f_ck + X)",
            substituted=f"max({f_ck:g} + 1.65*{std_dev_s:.2f} = {eq1:.2f}, {f_ck:g} + {x_factor:g} = {eq2:.2f})",
            result_display=f"{f_ck_prime:.2f} (governed by {gov_eq})",
            units="N/mm2",
            code_reference="IS 10262:2019, Cl. 4.2, Table 1 (PDF pp. 4-5)",
            rule_classification="code_guideline",
            notes=step2_notes,
        )
    )

    # Step 4: Entrapped Air Content
    if inputs.entrapped_air_pct is not None:
        air_pct = float(inputs.entrapped_air_pct)
        air_ref = "User-supplied air content (IS 10262:2019 Cl. 5.2.1)"
    else:
        # Note: SCC uses Ordinary/Standard Table 3 for entrapped air (IS 10262 Annex E-4)
        air_method = "ordinary_standard" if inputs.methodology == "scc" else inputs.methodology
        air_val, air_ref, air_warns = get_entrapped_air_percent(inputs.msa_mm, air_method)
        verification_flags.extend(air_warns)
        if air_val is None:
            return MixDesignResult(
                inputs=inputs,
                is_valid=False,
                validation_errors=air_warns,
            )
        air_pct = air_val

    steps.append(
        CalculationStep(
            step_number=3,
            title="Entrapped Air Content",
            formula="Lookup by nominal maximum size of aggregate (MSA)",
            substituted=f"Methodology = {inputs.methodology}, MSA = {inputs.msa_mm:g} mm",
            result_display=f"{air_pct:.2f}% ({air_pct/100.0:.4f} m3/m3)",
            units="% volume",
            code_reference=air_ref,
            rule_classification="code_guideline",
        )
    )

    # Step 5: Preliminary w/c from Strength vs. Durability Cap
    dur_limits = get_exposure_limits(
        inputs.exposure, inputs.concrete_type, inputs.msa_mm, inputs.methodology
    )
    dur_max_wc = float(dur_limits["max_free_w_c"])
    unverified_curve = False

    if inputs.manual_w_c_override is not None:
        strength_wc: Optional[float] = float(inputs.manual_w_c_override)
        wc_ref = "User manual w/c override (IS 10262:2019 Cl. 5.1)"
        unverified_curve = True
        assumptions.append(f"Manual w/c = {strength_wc:.3f} entered by user.")
    elif inputs.methodology == "high_strength":
        strength_wc, wc_warns, wc_ref = select_wc_from_hsc_table8(
            f_ck_prime, inputs.msa_mm, inputs.hsc_table8_interpolation
        )
        verification_flags.extend(wc_warns)
        if strength_wc is None:
            unverified_curve = True
    else:
        curve_key, c_notes, curve_ref = select_fig1_curve_key(
            inputs.cement_type, inputs.cement_28d_strength_mpa
        )
        assumptions.extend(c_notes)
        if curve_key is None:
            verification_flags.extend(c_notes)
            strength_wc = None
            wc_ref = curve_ref
            unverified_curve = True
        else:
            strength_wc, interp_warns = interpolate_wc_from_fig1(f_ck_prime, curve_key)
            assumptions.extend(interp_warns)
            wc_ref = curve_ref
            if strength_wc is None:
                verification_flags.extend(interp_warns)
                unverified_curve = True

    if strength_wc is None:
        # Cannot proceed without valid w/c (do not invent values!)
        return MixDesignResult(
            inputs=inputs,
            is_valid=False,
            validation_errors=verification_flags
            or ["Unable to determine strength-based w/c ratio from code curves; provide manual w/c override."],
            verification_flags=verification_flags,
            assumptions_applied=assumptions,
        )

    adopted_wc = min(strength_wc, dur_max_wc)
    steps.append(
        CalculationStep(
            step_number=4,
            title="Preliminary Free w/c Ratio Selection",
            formula="w/c_adopted = min(w/c_strength, w/c_durability_max)",
            substituted=f"min({strength_wc:.3f}, {dur_max_wc:.2f} [{inputs.exposure} {inputs.concrete_type}])",
            result_display=f"{adopted_wc:.3f}",
            units="ratio by mass",
            code_reference=f"{wc_ref}; IS 456:2000 Table 5 (PDF p. 33)",
            rule_classification="empirical_graph_digitized"
            if inputs.methodology in ("ordinary_standard", "scc", "mass_concrete")
            else "code_guideline",
        )
    )

    # Step 6: Mixing Water Content Selection & Adjustments
    if inputs.methodology == "scc":
        w_base_50 = inputs.scc_initial_water_kg_m3
        w_shape_slump = inputs.scc_initial_water_kg_m3
        w_net = float(round(inputs.scc_initial_water_kg_m3)) if inputs.round_intermediate_bis_style else inputs.scc_initial_water_kg_m3
        if not (150.0 <= w_net <= 210.0):
            verification_flags.append(
                f"SCC water content {w_net:.1f} kg/m3 is outside IS 10262:2019 Cl. 8.3(b) typical range (150-210 kg/m3)."
            )
        steps.append(
            CalculationStep(
                step_number=5,
                title="SCC Mixing Water Selection",
                formula="User-selected initial water within 150-210 kg/m3 (with HRWRA)",
                substituted=f"Selected initial water = {inputs.scc_initial_water_kg_m3:g} kg/m3",
                result_display=f"{w_net:.1f}",
                units="kg/m3",
                code_reference="IS 10262:2019, Cl. 8.3(b), Annex E-7.1 (PDF pp. 14, 32)",
                rule_classification="code_guideline",
            )
        )
    else:
        w_base_opt, w_ref, w_warns = get_base_water_content(
            inputs.msa_mm, inputs.methodology, inputs.air_entrained
        )
        verification_flags.extend(w_warns)
        if w_base_opt is None:
            return MixDesignResult(inputs=inputs, is_valid=False, validation_errors=w_warns)
        w_base_50 = w_base_opt
        shape_red, shape_ref, shape_warns = get_shape_water_reduction(
            inputs.coarse_aggregate_shape, inputs.msa_mm, inputs.methodology
        )
        verification_flags.extend(shape_warns)
        eff_red_pct = 0.0 if inputs.admixture_type == "None" else inputs.admixture_water_reduction_pct
        w_after_shape, w_shape_slump, w_net = compute_net_mixing_water(
            w_base_50,
            shape_red,
            inputs.required_slump_mm,
            eff_red_pct,
            inputs.round_intermediate_bis_style,
        )
        steps.append(
            CalculationStep(
                step_number=5,
                title="Mixing Water Content (Shape, Slump & Admixture Adjustments)",
                formula="W_net = (W_50 - dW_shape) * [1 + 0.03*(Slump - 50)/25] * (1 - R_admix/100)",
                substituted=(
                    f"({w_base_50:g} - {shape_red:g}) * [1 + 0.03*({inputs.required_slump_mm:g}-50)/25] "
                    f"* (1 - {eff_red_pct:g}/100) = {w_shape_slump:.2f} * {1 - eff_red_pct/100:.3f}"
                ),
                result_display=f"{w_net:.1f}",
                units="kg/m3",
                code_reference=f"{w_ref}; {shape_ref}",
                rule_classification="code_guideline",
            )
        )

    # Step 7: Cementitious Materials Content & SCM Split
    m_cm_initial = w_net / adopted_wc
    if inputs.round_intermediate_bis_style:
        m_cm_initial = float(round(m_cm_initial))

    has_scm = (inputs.fly_ash_pct + inputs.ggbs_pct + inputs.silica_fume_pct) > 0
    inc_pct = inputs.cementitious_increase_pct if has_scm or inputs.cementitious_increase_pct > 0 else 0.0
    m_cm_increased = m_cm_initial * (1.0 + inc_pct / 100.0)
    if inputs.round_intermediate_bis_style:
        m_cm_increased = float(round(m_cm_increased))

    min_cem_dur = float(dur_limits["min_cement_adjusted"])
    m_cm_final = max(m_cm_increased, min_cem_dur)

    if inputs.round_intermediate_bis_style:
        # BIS Annex B/C/F rounds Fly Ash and GGBS to nearest integer kg while keeping SF exact (e.g. 26.75 kg)
        m_fly_ash = float(round(m_cm_final * (inputs.fly_ash_pct / 100.0)))
        m_ggbs = float(round(m_cm_final * (inputs.ggbs_pct / 100.0)))
        m_silica_fume = float(round(m_cm_final * (inputs.silica_fume_pct / 100.0), 2))
        m_opc = float(round(m_cm_final - m_fly_ash - m_ggbs - m_silica_fume, 2))
        m_admix = (
            0.0
            if inputs.admixture_type == "None"
            else round(m_cm_final * (inputs.admixture_dosage_pct / 100.0), 2)
        )
    else:
        # Preserve full floating-point precision internally (Audit Item 5)
        m_fly_ash = m_cm_final * (inputs.fly_ash_pct / 100.0)
        m_ggbs = m_cm_final * (inputs.ggbs_pct / 100.0)
        m_silica_fume = m_cm_final * (inputs.silica_fume_pct / 100.0)
        m_opc = m_cm_final - m_fly_ash - m_ggbs - m_silica_fume
        m_admix = 0.0 if inputs.admixture_type == "None" else m_cm_final * (inputs.admixture_dosage_pct / 100.0)

    # Liquid admixture water accounting per IS 10262:2019 Cl. 5.1.1 Note & Cl. 6.2.4 Note (Audit Item 4)
    w_admix = (
        0.0
        if (m_admix <= 0.0 or inputs.admixture_dry_content_pct is None)
        else m_admix * (1.0 - inputs.admixture_dry_content_pct / 100.0)
    )
    w_batch_ssd = w_net - w_admix
    if w_batch_ssd < -1e-9:
        return MixDesignResult(
            inputs=inputs,
            is_valid=False,
            mathematical_validity_status="Invalid",
            code_compliance_status="Verification Required",
            material_suitability_status="Verification Required",
            validation_errors=[
                f"Physically infeasible water balance: liquid admixture water ({w_admix:.2f} kg/m3 from "
                f"dosage {m_admix:.2f} kg/m3 at {inputs.admixture_dry_content_pct:.1f}% dry solids) exceeds "
                f"required total mixing water ({w_net:.2f} kg/m3), leaving negative SSD batching water ({w_batch_ssd:.2f} kg/m3)."
            ],
        )
    w_batch_ssd = max(w_batch_ssd, 0.0)

    # Exact w/cm from actual final constituent masses (Audit Item 5)
    actual_m_cm = m_opc + m_fly_ash + m_ggbs + m_silica_fume
    actual_w_cm_exact = (w_batch_ssd + w_admix) / actual_m_cm
    final_w_cm = round(actual_w_cm_exact, 3) if inputs.round_intermediate_bis_style else round(actual_w_cm_exact, 4)

    steps.append(
        CalculationStep(
            step_number=6,
            title="Cementitious Materials, Admixture Water & SCM Content",
            formula="M_cm = max((W_net / w/c) * (1 + I_cm/100), M_c,min); W_batch,SSD = W_net - W_admix; w/cm = (W_batch,SSD + W_admix) / M_cm",
            substituted=(
                f"Initial = {m_cm_initial:.2f} kg/m3, Trial increase = +{inc_pct:g}%, "
                f"Min durability = {min_cem_dur:g} kg/m3 -> M_cm = {actual_m_cm:.2f} kg/m3; "
                f"OPC={m_opc:.2f}, FA={m_fly_ash:.2f}, GGBS={m_ggbs:.2f}, SF={m_silica_fume:.2f}; "
                f"W_admix={w_admix:.2f}, W_batch,SSD={w_batch_ssd:.2f} kg/m3"
            ),
            result_display=f"M_cm = {actual_m_cm:.2f} kg/m3 (actual w/cm = {actual_w_cm_exact:.4f})",
            units="kg/m3",
            code_reference="IS 10262:2019, Cl. 5.1.1 Note, 5.4.1, 6.2.4 Note, 6.2.6, 9.6.1 (PDF pp. 5, 7, 10, 15-16); IS 456 Table 5 & 6",
            rule_classification="code_guideline",
        )
    )

    # Liquid admixture water check note (IS 10262 Cl. 5.1.1 Note)
    if (
        inputs.admixture_type != "None"
        and inputs.admixture_dosage_pct > 0.0
        and (dur_max_wc - actual_w_cm_exact) <= 0.02 + 1e-12
        and inputs.admixture_dry_content_pct is None
    ):
        verification_flags.append(
            "Adopted w/cm is near durability limit; verify water contributed by liquid admixture (IS 10262:2019 Cl. 5.1.1 Note)."
        )

    # Step 8: Paste & Admixture Volumes (m3) -- no double counting of admixture water
    # w_batch_ssd is added tap water volume; m_admix / (G_admix * 1000) is full liquid admixture volume.
    v_air = air_pct / 100.0
    v_cement = m_opc / (inputs.cement_sg * 1000.0)
    v_fly_ash = m_fly_ash / (inputs.fly_ash_sg * 1000.0) if m_fly_ash > 0 else 0.0
    v_ggbs = m_ggbs / (inputs.ggbs_sg * 1000.0) if m_ggbs > 0 else 0.0
    v_sf = m_silica_fume / (inputs.silica_fume_sg * 1000.0) if m_silica_fume > 0 else 0.0
    v_water = w_batch_ssd / 1000.0
    v_total_free_water = w_net / 1000.0
    v_admix = m_admix / (inputs.admixture_sg * 1000.0) if m_admix > 0 else 0.0

    # Step 9: Aggregate Proportions & Masses (SSD)
    ca_vol_ref: Optional[float] = None
    ca_vol_adj: Optional[float] = None
    fa_vol_adj: Optional[float] = None
    scc_powder: Optional[float] = None
    scc_wp_ratio: Optional[float] = None
    mass_mortar: Optional[float] = None

    if inputs.methodology == "scc":
        # IS 10262:2019 Section 4 (Annex E-7.3 to E-7.5)
        scc_powder = inputs.scc_powder_content_kg_m3
        fa_fines_req = scc_powder - m_cm_final
        if fa_fines_req <= 0:
            return MixDesignResult(
                inputs=inputs,
                is_valid=False,
                validation_errors=[
                    f"SCC total powder ({scc_powder:g} kg/m3) must exceed cementitious content ({m_cm_final:g} kg/m3)."
                ],
            )
        m_fa_ssd_raw = fa_fines_req / (inputs.scc_fa_fines_lt_0_125mm_pct / 100.0)
        m_fa_ssd = float(round(m_fa_ssd_raw)) if inputs.round_intermediate_bis_style else m_fa_ssd_raw
        v_fa = m_fa_ssd / (inputs.fine_aggregate_sg * 1000.0)
        v_ca = (1.0 - v_air) - (v_water + v_cement + v_fly_ash + v_ggbs + v_sf + v_admix + v_fa)
        if v_ca <= 0.05:
            return MixDesignResult(
                inputs=inputs,
                is_valid=False,
                mathematical_validity_status="Invalid",
                code_compliance_status="Verification Required",
                material_suitability_status="Verification Required",
                validation_errors=[
                    f"Insufficient remaining volume for coarse aggregate in SCC (V_ca = {v_ca:.4f} m3). "
                    "Reduce powder content or adjust fine aggregate fines %."
                ],
            )
        m_ca_ssd_raw = v_ca * inputs.coarse_aggregate_sg * 1000.0
        m_ca_ssd = float(round(m_ca_ssd_raw)) if inputs.round_intermediate_bis_style else m_ca_ssd_raw

        v_powder = v_cement + v_fly_ash + v_ggbs + v_sf + (fa_fines_req / (inputs.fine_aggregate_sg * 1000.0))
        scc_wp_ratio = round(v_total_free_water / v_powder, 3)
        if not (0.85 <= scc_wp_ratio <= 1.10):
            verification_flags.append(
                f"SCC water-to-powder volume ratio ({scc_wp_ratio:.3f}) is outside IS 10262:2019 Cl. 8.1 Note range [0.85, 1.10]."
            )
        fa_mass_share = 100.0 * m_fa_ssd / (m_fa_ssd + m_ca_ssd)
        if not (48.0 <= fa_mass_share <= 60.0):
            verification_flags.append(
                f"SCC fine aggregate share ({fa_mass_share:.1f}% of total aggregate) is outside IS 10262:2019 Cl. 8.3(a) typical range [48%, 60%]."
            )
        v_all_agg = v_ca + v_fa
        ca_vol_adj = round(v_ca / v_all_agg, 4)
        fa_vol_adj = round(1.0 - ca_vol_adj, 4)

        steps.append(
            CalculationStep(
                step_number=7,
                title="SCC Powder, Fine Aggregate & Coarse Aggregate Content",
                formula="FA = (Powder - M_cm) / (p_<0.125/100); V_ca = (1 - V_air) - (V_paste + V_admix + V_fa)",
                substituted=(
                    f"Powder={scc_powder:g}, FA_fines={fa_fines_req:.1f} kg/m3, "
                    f"V_powder={v_powder:.4f} m3, V_w/V_powder={scc_wp_ratio:.3f}"
                ),
                result_display=f"FA(SSD) = {m_fa_ssd:g} kg/m3, CA(SSD) = {m_ca_ssd:g} kg/m3",
                units="kg/m3",
                code_reference="IS 10262:2019, Cl. 8.1-8.3, Annex E-7.3 to E-7.5 (PDF pp. 13-14, 32-33)",
                rule_classification="code_guideline",
            )
        )
    else:
        ca_ref, ca_wc_adj, ca_final, ca_table_ref, ca_warns = get_coarse_aggregate_volume_fraction(
            inputs.msa_mm,
            inputs.fine_aggregate_zone,
            actual_w_cm_exact,
            inputs.methodology,
            inputs.is_pumpable,
            inputs.pumpable_ca_reduction_pct,
            inputs.hsc_apply_table10_wc_slope,
        )
        verification_flags.extend(ca_warns)
        if ca_ref is None or ca_final is None:
            return MixDesignResult(
                inputs=inputs,
                is_valid=False,
                mathematical_validity_status="Invalid",
                code_compliance_status="Verification Required",
                material_suitability_status="Verification Required",
                validation_errors=ca_warns,
            )
        ca_vol_ref = ca_ref
        ca_vol_adj = ca_final
        fa_vol_adj = round(1.0 - ca_vol_adj, 4) if inputs.round_intermediate_bis_style else (1.0 - ca_vol_adj)

        v_all_agg = (1.0 - v_air) - (v_cement + v_fly_ash + v_ggbs + v_sf + v_water + v_admix)
        if v_all_agg <= 0.1:
            return MixDesignResult(
                inputs=inputs,
                is_valid=False,
                mathematical_validity_status="Invalid",
                code_compliance_status="Verification Required",
                material_suitability_status="Verification Required",
                validation_errors=[
                    f"Invalid paste volume: remaining aggregate volume V_agg = {v_all_agg:.4f} m3 is non-physical."
                ],
            )
        m_ca_ssd_raw = v_all_agg * ca_vol_adj * inputs.coarse_aggregate_sg * 1000.0
        m_fa_ssd_raw = v_all_agg * fa_vol_adj * inputs.fine_aggregate_sg * 1000.0
        m_ca_ssd = float(round(m_ca_ssd_raw)) if inputs.round_intermediate_bis_style else m_ca_ssd_raw
        m_fa_ssd = float(round(m_fa_ssd_raw)) if inputs.round_intermediate_bis_style else m_fa_ssd_raw
        v_ca = m_ca_ssd / (inputs.coarse_aggregate_sg * 1000.0)
        v_fa = m_fa_ssd / (inputs.fine_aggregate_sg * 1000.0)

        steps.append(
            CalculationStep(
                step_number=7,
                title="Coarse & Fine Aggregate Volume Fractions",
                formula="P_ca = [P_ca,ref + 0.2*(w/c_ref - w/cm)] * (1 - R_pump/100); P_fa = 1 - P_ca",
                substituted=(
                    f"Table ref P_ca = {ca_vol_ref:.3f}, w/cm-adjusted = {ca_wc_adj:.4f}, "
                    f"pumpable={inputs.is_pumpable} -> P_ca = {ca_vol_adj:.4f}, P_fa = {fa_vol_adj:.4f}"
                ),
                result_display=f"P_ca = {ca_vol_adj:.4f}, P_fa = {fa_vol_adj:.4f}",
                units="volume fraction",
                code_reference=f"{ca_table_ref} & Cl. 5.5.1/5.5.2 (PDF pp. 7-8)",
                rule_classification="code_guideline",
            )
        )
        steps.append(
            CalculationStep(
                step_number=8,
                title="Absolute Volume Aggregate Masses (SSD)",
                formula="V_agg = (1 - V_air) - (V_paste + V_admix); M_agg = V_agg * P_agg * G_agg * 1000",
                substituted=(
                    f"V_agg = {v_all_agg:.4f} m3; CA = {v_all_agg:.4f}*{ca_vol_adj:.4f}*{inputs.coarse_aggregate_sg:g}*1000; "
                    f"FA = {v_all_agg:.4f}*{fa_vol_adj:.4f}*{inputs.fine_aggregate_sg:g}*1000"
                ),
                result_display=f"CA(SSD) = {m_ca_ssd:g} kg/m3, FA(SSD) = {m_fa_ssd:g} kg/m3",
                units="kg/m3",
                code_reference="IS 10262:2019, Cl. 5.7, 6.2.8, 9.8 (PDF pp. 8, 11, 16)",
                rule_classification="code_guideline",
            )
        )

        if inputs.methodology == "mass_concrete":
            mass_mortar = round(v_cement + v_fly_ash + v_ggbs + v_sf + v_water + v_admix + v_fa + v_air, 4)
            ok_mortar, mortar_note = check_mass_concrete_mortar_content(
                mass_mortar, inputs.msa_mm, inputs.coarse_aggregate_shape
            )
            if ok_mortar is False:
                verification_flags.append(mortar_note)

    # Step 10: Field Moisture & Absorption Adjustments
    m_ca_site, w_delta_ca, ca_state = adjust_aggregate_for_moisture(
        m_ca_ssd,
        inputs.coarse_aggregate_absorption_pct,
        inputs.coarse_aggregate_moisture_pct,
        round_mass=inputs.round_intermediate_bis_style,
        moisture_basis=inputs.aggregate_moisture_basis,
    )
    m_fa_site, w_delta_fa, fa_state = adjust_aggregate_for_moisture(
        m_fa_ssd,
        inputs.fine_aggregate_absorption_pct,
        inputs.fine_aggregate_moisture_pct,
        round_mass=inputs.round_intermediate_bis_style,
        moisture_basis=inputs.aggregate_moisture_basis,
    )
    w_site_added_raw = w_batch_ssd + w_delta_ca + w_delta_fa
    if w_site_added_raw < -1e-9:
        return MixDesignResult(
            inputs=inputs,
            is_valid=False,
            mathematical_validity_status="Invalid",
            code_compliance_status="Verification Required",
            material_suitability_status="Verification Required",
            validation_errors=[
                f"Physically infeasible batching condition: site mixing water to add is negative "
                f"({w_site_added_raw:.2f} kg/m3 = SSD batch water {w_batch_ssd:.2f} + CA delta {w_delta_ca:+.2f} + "
                f"FA delta {w_delta_fa:+.2f}). Aggregate free surface moisture (and/or admixture water) exceeds "
                "required net mixing water. Partially dry the aggregate stockpiles or adjust mix parameters."
            ],
        )
    w_site_added = round(max(w_site_added_raw, 0.0), 2)
    basis_note = (
        "oven-dry mass basis (IS 2386 Part 3)"
        if inputs.aggregate_moisture_basis == "oven_dry"
        else "BIS Annex B SSD shortcut for wet aggregate"
    )
    steps.append(
        CalculationStep(
            step_number=len(steps) + 1,
            title="Field Moisture & Absorption Adjustments",
            formula="M_od = M_SSD/(1+A/100); M_site = M_od*(1+m_t/100); W_add = W_batch,SSD + dW_CA + dW_FA",
            substituted=(
                f"Basis={basis_note}; CA ({ca_state}): {m_ca_site:.2f} kg/m3 (dW={w_delta_ca:+.2f}); "
                f"FA ({fa_state}): {m_fa_site:.2f} kg/m3 (dW={w_delta_fa:+.2f})"
            ),
            result_display=f"Water to add = {w_site_added:g} kg/m3",
            units="kg/m3",
            code_reference="IS 10262:2019, Annex A-11, B-11 (PDF pp. 20, 24); IS 456:2000 Cl. 10.2.5; IS 2386 (Part 3)",
            rule_classification="mandatory_code_requirement",
        )
    )

    # Step 11: Volume Balance Verification
    volumes = {
        "Cement": round(v_cement, 5),
        "Fly Ash": round(v_fly_ash, 5),
        "GGBS": round(v_ggbs, 5),
        "Silica Fume": round(v_sf, 5),
        "Water": round(v_water, 5),
        "Chemical Admixture": round(v_admix, 5),
        "Fine Aggregate": round(v_fa, 5),
        "Coarse Aggregate": round(v_ca, 5),
        "Entrapped Air": round(v_air, 5),
    }
    total_vol = round(sum(volumes.values()), 5)
    vol_err = round(total_vol - 1.0, 5)

    # Step 12: Mix Ratio & Fresh Density
    ratio_fa = m_fa_ssd / actual_m_cm if actual_m_cm > 0 else 0.0
    ratio_ca = m_ca_ssd / actual_m_cm if actual_m_cm > 0 else 0.0
    mix_ratio_str = f"1 : {ratio_fa:.2f} : {ratio_ca:.2f}"
    fresh_density = round(
        m_opc + m_fly_ash + m_ggbs + m_silica_fume + w_batch_ssd + m_fa_ssd + m_ca_ssd + m_admix,
        1,
    )

    # Step 13: Durability & Material Suitability Check (unrounded full-precision actual final proportions)
    durability = evaluate_durability(
        inputs=inputs,
        f_ck_mpa=f_ck,
        adopted_w_cm=actual_w_cm_exact,
        total_cementitious_kg_m3=actual_m_cm,
        opc_cement_kg_m3=m_opc,
        has_unverified_strength_curve=unverified_curve,
        extra_verification_flags=verification_flags,
    )

    # Step 14: Cost & Carbon (charge external tap water w_batch_ssd + full liquid admixture m_admix)
    total_cost, cost_breakdown = calculate_mix_cost(
        inputs, m_opc, m_fly_ash, m_ggbs, m_silica_fume, w_batch_ssd, m_fa_ssd, m_ca_ssd, m_admix
    )
    total_carbon, carbon_breakdown, binder_intensity = calculate_embodied_carbon(
        inputs, m_opc, m_fly_ash, m_ggbs, m_silica_fume, w_batch_ssd, m_fa_ssd, m_ca_ssd, m_admix
    )

    return MixDesignResult(
        inputs=inputs,
        is_valid=True,
        validation_errors=[],
        verification_flags=verification_flags,
        assumptions_applied=assumptions,
        f_ck_mpa=f_ck,
        std_dev_s_mpa=round(std_dev_s, 3),
        x_factor_mpa=x_factor,
        target_mean_strength_mpa=round(f_ck_prime, 2),
        cube_wet_sieved_target_mpa=round(cube_wet_target, 2) if cube_wet_target is not None else None,
        strength_based_w_c=strength_wc,
        durability_max_w_c=dur_max_wc,
        initial_adopted_w_c=adopted_wc,
        final_w_cm=final_w_cm,
        entrapped_air_pct=air_pct,
        water_base_50mm_kg_m3=w_base_50,
        water_after_shape_slump_kg_m3=round(w_shape_slump, 2),
        water_net_ssd_kg_m3=round(w_net, 2),
        admixture_water_kg_m3=round(w_admix, 2),
        batching_water_ssd_kg_m3=round(w_batch_ssd, 2),
        total_cementitious_kg_m3=round(actual_m_cm, 2),
        cement_kg_m3=round(m_opc, 2),
        fly_ash_kg_m3=round(m_fly_ash, 2),
        ggbs_kg_m3=round(m_ggbs, 2),
        silica_fume_kg_m3=round(m_silica_fume, 2),
        admixture_kg_m3=round(m_admix, 2),
        ca_volume_fraction_ref=ca_vol_ref,
        ca_volume_fraction_adjusted=round(ca_vol_adj, 4) if ca_vol_adj is not None else None,
        fa_volume_fraction_adjusted=round(fa_vol_adj, 4) if fa_vol_adj is not None else None,
        coarse_aggregate_ssd_kg_m3=round(m_ca_ssd, 2),
        fine_aggregate_ssd_kg_m3=round(m_fa_ssd, 2),
        water_to_add_site_kg_m3=w_site_added,
        coarse_aggregate_site_kg_m3=round(m_ca_site, 2),
        fine_aggregate_site_kg_m3=round(m_fa_site, 2),
        ca_moisture_state=ca_state,
        fa_moisture_state=fa_state,
        volumes_m3=volumes,
        total_volume_m3=total_vol,
        volume_balance_error_m3=vol_err,
        mix_ratio_by_mass=mix_ratio_str,
        fresh_density_ssd_kg_m3=fresh_density,
        scc_powder_kg_m3=scc_powder,
        scc_water_powder_vol_ratio=scc_wp_ratio,
        mass_mortar_content_m3=mass_mortar,
        mathematical_validity_status="Valid",
        code_compliance_status=durability.code_compliance_status,
        material_suitability_status=durability.material_suitability_status,
        lab_validation_status="Required (Theoretical Trial Mix Only — Lab Validation Mandatory)",
        is_experimentally_validated=False,
        durability=durability,
        total_cost_inr_per_m3=total_cost,
        cost_breakdown_inr=cost_breakdown,
        total_carbon_kgco2e_per_m3=total_carbon,
        carbon_breakdown_kgco2e=carbon_breakdown,
        binder_carbon_intensity=binder_intensity,
        calculation_steps=steps,
    )
