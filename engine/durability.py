"""Independent durability and specification compliance checker per IS 456:2000 & IS 10262:2019."""

from __future__ import annotations

from typing import Optional

from engine.knowledge_base import get_admixture_data, get_aggregate_data, get_durability_data
from engine.models import ComplianceState, DurabilityCheckItem, DurabilityResult, MixDesignInput
from engine.strength import get_grade_characteristic_strength


def get_exposure_limits(
    exposure: str,
    concrete_type: str,
    msa_mm: float,
    methodology: str = "ordinary_standard",
) -> dict[str, object]:
    """Retrieve IS 456:2000 Table 5 & Table 6 limits for exposure, concrete type, and MSA."""
    dur = get_durability_data()
    t5 = dur["exposure_mix_limits_20mm_msa"]
    cat_key = "plain_concrete" if concrete_type == "Plain" else "reinforced_concrete"
    row = t5[cat_key][exposure]

    min_cement_20mm = float(row["min_cement_kg_m3"])
    max_wc = float(row["max_free_w_c"])
    min_grade = row["min_grade"]

    t6 = dur["minimum_cement_adjustment_by_msa"]["adjustments_kg_per_m3"]
    msa_key = str(int(round(msa_mm))) if float(msa_mm).is_integer() else str(msa_mm)
    msa_adj: Optional[float] = None
    msa_note = ""

    if msa_key in t6:
        msa_adj = float(t6[msa_key])
    elif methodology == "mass_concrete" and msa_mm >= 40.0:
        # Matches IS 10262:2019 Annex F-7 applying Table 6's 40 mm deduction (-30 kg/m3) to 150 mm MSA
        msa_adj = -30.0
        msa_note = (
            f"IS 456:2000 Table 6 stops at 40 mm; -30 kg/m3 applied for {msa_mm:g} mm mass concrete "
            "following IS 10262:2019 Annex F-7 (PDF p. 35)."
        )
    else:
        msa_adj = None
        msa_note = (
            f"MSA {msa_mm:g} mm is not listed in IS 456:2000 Table 6 (only 10, 20, 40 mm tabulated)."
        )

    min_cement_adj = min_cement_20mm + (msa_adj if msa_adj is not None else 0.0)
    return {
        "min_cement_20mm": min_cement_20mm,
        "msa_adjustment": msa_adj,
        "min_cement_adjusted": min_cement_adj,
        "max_free_w_c": max_wc,
        "min_grade": min_grade,
        "msa_note": msa_note,
    }


def _worst_status(statuses: list[ComplianceState]) -> ComplianceState:
    if "Fail" in statuses:
        return "Fail"
    if "Verification Required" in statuses:
        return "Verification Required"
    return "Pass"


def evaluate_durability(
    inputs: MixDesignInput,
    f_ck_mpa: float,
    adopted_w_cm: float,
    total_cementitious_kg_m3: float,
    opc_cement_kg_m3: float,
    has_unverified_strength_curve: bool = False,
    extra_verification_flags: Optional[list[str]] = None,
) -> DurabilityResult:
    """Perform independent code-limit durability and material suitability evaluation.

    Uses full-precision proportions and separates mandatory IS 456 code-limit checks
    from material/SCM suitability checks (IS 10262:2019, IS 383:2016, IS 3812-1, IS 16714).
    """
    dur = get_durability_data()
    code_checks: list[DurabilityCheckItem] = []
    suitability_checks: list[DurabilityCheckItem] = []
    warnings: list[str] = []

    limits = get_exposure_limits(
        inputs.exposure,
        inputs.concrete_type,
        inputs.msa_mm,
        inputs.methodology,
    )

    # 1. Minimum concrete grade check (IS 456 Table 5 + Cl. 8.2.8 coastal)
    min_grade_str: Optional[str] = limits["min_grade"]  # type: ignore[assignment]
    if inputs.coastal_or_seawater:
        coastal_min = "M20" if inputs.concrete_type == "Plain" else "M30"
        coastal_fck = get_grade_characteristic_strength(coastal_min) or 0.0
        t5_fck = get_grade_characteristic_strength(min_grade_str) if min_grade_str else 0.0
        if coastal_fck > (t5_fck or 0.0):
            min_grade_str = coastal_min

    if min_grade_str is None:
        code_checks.append(
            DurabilityCheckItem(
                check_name="Minimum Concrete Grade (Exposure)",
                calculated_value=f"{inputs.grade} ({f_ck_mpa:g} MPa)",
                permissible_limit="Not specified (Plain, Mild)",
                code_reference="IS 456:2000, Table 5 Note 2 (PDF p. 33)",
                status="Pass",
                rule_classification="mandatory_code_requirement",
            )
        )
    else:
        req_fck = get_grade_characteristic_strength(min_grade_str) or 0.0
        grade_status: ComplianceState = "Pass" if f_ck_mpa >= req_fck else "Fail"
        ref = "IS 456:2000, Cl. 6.1.2, 8.2.4.1, Table 5 (PDF p. 33)"
        if inputs.coastal_or_seawater:
            ref += " & Cl. 8.2.8 (PDF p. 34)"
        code_checks.append(
            DurabilityCheckItem(
                check_name="Minimum Concrete Grade (Exposure)",
                calculated_value=f"{inputs.grade} ({f_ck_mpa:g} MPa)",
                permissible_limit=f">= {min_grade_str} ({req_fck:g} MPa)",
                code_reference=ref,
                status=grade_status,
                rule_classification="mandatory_code_requirement",
            )
        )

    # 2. Maximum free w/c or w/cm ratio check (Table 5, and Table 4 if sulphate class given)
    max_wc_limit = float(limits["max_free_w_c"])
    wc_ref = "IS 456:2000, Cl. 8.2.4.1, Table 5 (PDF p. 33)"
    if inputs.sulphate_class is not None:
        s_classes = dur["sulphate_attack_requirements"]["classes"]
        matched = next((c for c in s_classes if c["class"] == inputs.sulphate_class), None)
        if matched:
            s_max_wcs = [float(opt["max_free_w_c"]) for opt in matched["options"]]
            s_wc = min(s_max_wcs)
            if s_wc < max_wc_limit:
                max_wc_limit = s_wc
                wc_ref = f"IS 456:2000, Table 4 Class {inputs.sulphate_class} (PDF p. 32)"

    # Compare full-precision actual final w/cm against governing limit (no rounding grace)
    wc_status: ComplianceState = "Pass" if adopted_w_cm <= max_wc_limit + 1e-12 else "Fail"
    wc_display = (
        f"{adopted_w_cm:.5f}"
        if abs(adopted_w_cm - max_wc_limit) < 0.002 and wc_status == "Fail"
        else f"{adopted_w_cm:.4f}"
    )
    code_checks.append(
        DurabilityCheckItem(
            check_name="Maximum Free Water-Cement / Binder Ratio",
            calculated_value=wc_display,
            permissible_limit=f"<= {max_wc_limit:.2f}",
            code_reference=wc_ref,
            status=wc_status,
            rule_classification="mandatory_code_requirement",
            details=(
                ""
                if wc_status == "Pass"
                else f"Actual full-precision w/cm ({adopted_w_cm:.5f}) exceeds governing maximum ({max_wc_limit:.2f})."
            ),
        )
    )

    # 3. Minimum cementitious content (Table 5 + Table 6 MSA adjustment)
    min_cem_limit = float(limits["min_cement_adjusted"])
    cem_ref = "IS 456:2000, Cl. 8.2.4.1, Table 5 & Table 6 (PDF pp. 33-34)"
    if limits["msa_adjustment"] is None:
        cem_status: ComplianceState = "Verification Required"
        cem_details = str(limits["msa_note"])
    else:
        cem_status = "Pass" if total_cementitious_kg_m3 >= min_cem_limit - 1e-12 else "Fail"
        cem_details = str(limits["msa_note"])
    if inputs.sulphate_class is not None:
        s_classes = dur["sulphate_attack_requirements"]["classes"]
        matched = next((c for c in s_classes if c["class"] == inputs.sulphate_class), None)
        if matched:
            s_min_cems = [float(opt["min_cement_kg_m3"]) for opt in matched["options"]]
            s_min = max(s_min_cems)
            if s_min > min_cem_limit:
                min_cem_limit = s_min
                cem_ref += f" & Table 4 Class {inputs.sulphate_class} (PDF p. 32)"
                if limits["msa_adjustment"] is not None:
                    cem_status = "Pass" if total_cementitious_kg_m3 >= min_cem_limit - 1e-12 else "Fail"

    code_checks.append(
        DurabilityCheckItem(
            check_name="Minimum Cement / Cementitious Content",
            calculated_value=f"{total_cementitious_kg_m3:.2f} kg/m3",
            permissible_limit=f">= {min_cem_limit:.0f} kg/m3",
            code_reference=cem_ref,
            status=cem_status,
            rule_classification="mandatory_code_requirement",
            details=cem_details,
        )
    )

    # 4. Maximum OPC cement content check (IS 456 Cl. 8.2.4.2: <= 450 kg/m3 excl. FA & GGBS)
    max_opc = float(dur["maximum_cement_content"]["max_opc_cement_kg_per_m3"])
    opc_status: ComplianceState = "Pass" if opc_cement_kg_m3 <= max_opc + 1e-12 else "Verification Required"
    opc_detail = (
        ""
        if opc_status == "Pass"
        else "Exceeds 450 kg/m3; permissible only with special design consideration for shrinkage, thermal cracking & ASR."
    )
    code_checks.append(
        DurabilityCheckItem(
            check_name="Maximum OPC Content (excl. Fly Ash & GGBS)",
            calculated_value=f"{opc_cement_kg_m3:.2f} kg/m3",
            permissible_limit=f"<= {max_opc:.0f} kg/m3",
            code_reference="IS 456:2000, Cl. 8.2.4.2 (PDF p. 32)",
            status=opc_status,
            rule_classification="code_guideline",
            details=opc_detail,
        )
    )

    # 5. Zone IV sand check in Reinforced Concrete (Material Suitability)
    if inputs.concrete_type == "Reinforced" and inputs.fine_aggregate_zone == "Zone IV":
        suitability_checks.append(
            DurabilityCheckItem(
                check_name="Fine Aggregate Zone IV in Reinforced Concrete",
                calculated_value="Zone IV",
                permissible_limit="Not recommended without suitability tests",
                code_reference="IS 10262:2019, Table 5 Note 4 (PDF p. 8); IS 383:2016, Table 9 Note 4 (PDF p. 9)",
                status="Verification Required",
                rule_classification="code_guideline",
                details="Laboratory suitability tests must ascertain performance of Zone IV sand in RCC.",
            )
        )

    # 6. Chemical admixture dosage caps (IS 456 Cl. 10.3.3)
    if inputs.admixture_type != "None":
        caps = get_admixture_data()["dosage_and_water_reduction_rules"]["mandatory_dosage_caps_is_456"][
            "max_percent_by_weight_of_cementitious_materials"
        ]
        if inputs.admixture_type == "Plasticizer":
            cap = float(caps["plasticisers"])
        else:
            cap = float(caps["superplasticisers"])
        adm_status: ComplianceState = "Pass" if inputs.admixture_dosage_pct <= cap + 1e-12 else "Verification Required"
        code_checks.append(
            DurabilityCheckItem(
                check_name="Chemical Admixture Dosage Limit",
                calculated_value=f"{inputs.admixture_dosage_pct:.2f}%",
                permissible_limit=f"<= {cap:.1f}% by mass of cementitious",
                code_reference="IS 456:2000, Cl. 10.3.3 (PDF p. 38)",
                status=adm_status,
                rule_classification="mandatory_code_requirement",
                details="" if adm_status == "Pass" else "Higher dosage requires manufacturer-constructor performance test agreement.",
            )
        )

    # 7. Sulphate Class 3-5 cement compatibility
    if inputs.sulphate_class is not None and inputs.sulphate_class >= 3:
        ctype = inputs.cement_type.upper()
        if inputs.sulphate_class in (4, 5) and ("OPC" in ctype or "PPC" in ctype):
            code_checks.append(
                DurabilityCheckItem(
                    check_name="Sulphate-Resistant Cement Compatibility",
                    calculated_value=inputs.cement_type,
                    permissible_limit="SRPC or Supersulphated Cement required (Class 4/5)",
                    code_reference="IS 456:2000, Table 4 (PDF p. 32)",
                    status="Fail",
                    rule_classification="code_guideline",
                    details="Class 4 and Class 5 sulphate exposure require Sulphate Resisting Portland Cement or Supersulphated Cement (with protective coating for Class 5).",
                )
            )

    # 8. Material Suitability — SCM Replacement Limits & External Standard Boundaries
    total_scm = inputs.fly_ash_pct + inputs.ggbs_pct + inputs.silica_fume_pct
    is_blended_cement = inputs.cement_type.upper() in ("PPC", "PSC")
    if is_blended_cement and total_scm > 0.0:
        suitability_checks.append(
            DurabilityCheckItem(
                check_name="Blended Cement + Additional Site SCM Suitability",
                calculated_value=f"{inputs.cement_type} + {total_scm:g}% site SCM",
                permissible_limit="Factory clinker-replacement undisclosed (IS 1489-1 / IS 455 absent)",
                code_reference="IS 456:2000, Cl. 5.2 & Table 5 Note 1 (PDF pp. 26, 33)",
                status="Verification Required",
                rule_classification="code_guideline",
                details=(
                    "Factory PPC/PSC already contains pozzolana/slag per external IS 1489 (Part 1)/IS 455 "
                    "(not supplied in /references/). Adding site SCMs requires mill test certificate and lab verification."
                ),
            )
        )

    if inputs.fly_ash_pct > 0.0:
        if inputs.methodology == "high_strength" or f_ck_mpa >= 65.0:
            fa_ok = 15.0 - 1e-12 <= inputs.fly_ash_pct <= 30.0 + 1e-12
            fa_limit = "15% - 30% (HSC guidance)"
            fa_ref = "IS 10262:2019, Cl. 6.1 Table 9 (PDF p. 11); IS 3812 (Part 1):2013"
        elif inputs.methodology == "scc":
            fa_ok = inputs.fly_ash_pct <= 35.0 + 1e-12
            fa_limit = "<= 35% (Annex E benchmark / IS 456 Annex J-3(b) 25-50%)"
            fa_ref = "IS 10262:2019, Annex E (PDF p. 32); IS 456:2000 Annex J-3(b) (PDF p. 20)"
        else:
            fa_ok = inputs.fly_ash_pct <= 30.0 + 1e-12
            fa_limit = "<= 30% verified in IS 10262 (IS 1489-1 not in /references/)"
            fa_ref = "IS 10262:2019, Table 9 & Annex B/F (PDF pp. 11, 21, 34); IS 456 Table 5 Note 1 (PDF p. 33)"
        suitability_checks.append(
            DurabilityCheckItem(
                check_name="Fly Ash Replacement Suitability",
                calculated_value=f"{inputs.fly_ash_pct:g}%",
                permissible_limit=fa_limit,
                code_reference=fa_ref,
                status="Pass" if fa_ok else "Verification Required",
                rule_classification="code_guideline",
                details=(
                    "Assumes fly ash conforms to IS 3812 (Part 1):2013."
                    if fa_ok
                    else "Exceeds reference benchmark range; external standard IS 1489 (Part 1) is unavailable in /references/ and experimental strength/durability validation is required."
                ),
            )
        )

    if inputs.ggbs_pct > 0.0:
        if inputs.methodology == "high_strength" or f_ck_mpa >= 65.0:
            gg_ok = 25.0 - 1e-12 <= inputs.ggbs_pct <= 50.0 + 1e-12
            gg_limit = "25% - 50% (HSC guidance)"
            gg_ref = "IS 10262:2019, Cl. 6.1 Table 9 (PDF p. 11); IS 16714:2018"
        else:
            gg_ok = inputs.ggbs_pct <= 50.0 + 1e-12
            gg_limit = "<= 50% (IS 10262 Table 9 & IS 16714 Table 2 Note 2; IS 455 not in /references/)"
            gg_ref = "IS 10262:2019, Table 9 & Annex C (PDF pp. 11, 24); IS 16714:2018 Table 2 (PDF p. 5)"
        suitability_checks.append(
            DurabilityCheckItem(
                check_name="GGBS Replacement Suitability",
                calculated_value=f"{inputs.ggbs_pct:g}%",
                permissible_limit=gg_limit,
                code_reference=gg_ref,
                status="Pass" if gg_ok else "Verification Required",
                rule_classification="code_guideline",
                details=(
                    "Assumes GGBS conforms to IS 16714:2018."
                    if gg_ok
                    else "GGBS > 50% exceeds supplied IS 10262 Table 9 / IS 16714 Table 2 SAI blend basis; external IS 455 is unavailable in /references/ and lab validation is required."
                ),
            )
        )

    if inputs.silica_fume_pct > 0.0:
        sf_ok = 5.0 - 1e-12 <= inputs.silica_fume_pct <= 10.0 + 1e-12
        suitability_checks.append(
            DurabilityCheckItem(
                check_name="Silica Fume Replacement Suitability",
                calculated_value=f"{inputs.silica_fume_pct:g}%",
                permissible_limit="5% - 10% (IS 456 Amend 2 & IS 10262 Table 9)",
                code_reference="IS 456:2000, Amend 2 Cl. 5.2.1.2 (PDF p. 16); IS 10262:2019 Table 9 (PDF p. 11)",
                status="Pass" if sf_ok else "Verification Required",
                rule_classification="code_guideline",
                details=(
                    "Requires conformity to external IS 15388 (not supplied in /references/)."
                    if sf_ok
                    else "Outside standard 5%-10% silica fume range (IS 15388 not supplied in /references/); experimental verification required."
                ),
            )
        )

    if total_scm > 0.0 or inputs.methodology == "scc":
        if inputs.methodology == "scc":
            tot_ok = 25.0 - 1e-12 <= total_scm <= 50.0 + 1e-12
            tot_limit = "25% - 50% total mineral admixture (SCC)"
            tot_ref = "IS 456:2000, Amend 3 Annex J-3(b) (PDF p. 20)"
        else:
            tot_ok = total_scm <= 50.0 + 1e-12
            tot_limit = "<= 50% total site SCM without external blend verification"
            tot_ref = "IS 10262:2019, Table 9 Note (PDF p. 11); IS 456:2000 Cl. 5.2 & Annex J-3(b)"
        if not tot_ok:
            suitability_checks.append(
                DurabilityCheckItem(
                    check_name="Total Combined SCM Suitability",
                    calculated_value=f"{total_scm:g}%",
                    permissible_limit=tot_limit,
                    code_reference=tot_ref,
                    status="Verification Required",
                    rule_classification="code_guideline",
                    details="Total SCM dosage falls outside verified supplied-code envelope; requires experimental durability and strength trials.",
                )
            )

    # 9. Unverified strength / w-c relationship flag
    if has_unverified_strength_curve or inputs.manual_w_c_override is not None:
        suitability_checks.append(
            DurabilityCheckItem(
                check_name="Strength vs. w/c Relationship Verification",
                calculated_value=f"w/c = {adopted_w_cm:.4f}",
                permissible_limit="Experimental or Fig. 1 / Table 8 verification",
                code_reference="IS 10262:2019, Cl. 5.1, 5.8 (PDF pp. 5, 8)",
                status="Verification Required",
                rule_classification="code_guideline",
                details="Manual w/c override or unmapped cement/target range used; confirm strength via laboratory trial batches.",
            )
        )

    # 10. Liquid admixture water check near durability w/c boundary (IS 10262 Cl. 5.1.1 Note)
    if (
        inputs.admixture_type != "None"
        and inputs.admixture_dosage_pct > 0.0
        and inputs.admixture_dry_content_pct is None
        and (max_wc_limit - adopted_w_cm) <= 0.02 + 1e-12
    ):
        suitability_checks.append(
            DurabilityCheckItem(
                check_name="Liquid Admixture Water Content Accounting",
                calculated_value=f"Dosage {inputs.admixture_dosage_pct:.2f}%, w/cm={adopted_w_cm:.4f} (limit {max_wc_limit:.2f}), dry content unspecified",
                permissible_limit="Provide admixture_dry_content_pct when w/cm is within 0.02 of durability limit",
                code_reference="IS 10262:2019, Cl. 5.1.1 Note & 6.2.4 Note (PDF pp. 5, 10)",
                status="Verification Required",
                rule_classification="code_guideline",
                details="Adopted w/cm is near the durability ceiling; water contributed by liquid admixture cannot be ignored without dry-solids accounting.",
            )
        )

    # 11. Any propagated unverified guideline flags (e.g. SCC Cl. 8.1/8.3 or Mass Concrete Table 15)
    for vf in extra_verification_flags or []:
        if "IS 10262:2019 Cl. 8.1" in vf or "IS 10262:2019 Cl. 8.3" in vf or "Table 15" in vf:
            warnings.append(vf)
            suitability_checks.append(
                DurabilityCheckItem(
                    check_name="Special Concrete Proportioning Guideline",
                    calculated_value="See warning",
                    permissible_limit="Within code guideline range",
                    code_reference="IS 10262:2019 (Cl. 8.1 / 8.3 / Table 15)",
                    status="Verification Required",
                    rule_classification="code_guideline",
                    details=vf,
                )
            )

    all_checks = code_checks + suitability_checks
    code_status = _worst_status([c.status for c in code_checks])
    suitability_status = _worst_status([c.status for c in suitability_checks])
    overall = _worst_status([code_status, suitability_status])
    is_compliant = overall == "Pass"

    if inputs.coastal_or_seawater:
        warnings.append(
            "Coastal/sea-water exposure: Do NOT use slag, broken brick, soft limestone, soft sandstone, or porous aggregates (IS 456:2000 Cl. 8.2.8.1, PDF p. 34)."
        )
    if inputs.fly_ash_pct > 0 or inputs.ggbs_pct > 0 or inputs.cement_type.upper() in ("PPC", "PSC"):
        warnings.append(
            "Blended cement / SCM concrete requires >= 10 days moist curing (14 days recommended) per IS 456:2000 Cl. 13.5.1 (PDF p. 40)."
        )

    return DurabilityResult(
        overall_status=overall,
        is_compliant=is_compliant,
        code_compliance_status=code_status,
        material_suitability_status=suitability_status,
        checks=all_checks,
        suitability_checks=suitability_checks,
        warnings=warnings,
    )
