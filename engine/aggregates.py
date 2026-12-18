"""Entrapped air, coarse/fine aggregate volume fractions, and SCC/Mass checks per IS 10262:2019."""

from __future__ import annotations

from typing import Optional

from engine.knowledge_base import get_aggregate_data


def get_entrapped_air_percent(msa_mm: float, methodology: str) -> tuple[Optional[float], str, list[str]]:
    """Return entrapped air content (% of concrete volume) per IS 10262:2019 Tables 3, 6, 11."""
    adata = get_aggregate_data()["entrapped_air_content_percent"]
    warnings: list[str] = []

    if methodology == "high_strength":
        tbl = adata["high_strength_concrete"]["values_by_msa_mm"]
        key = f"{msa_mm:.1f}"
        ref = "IS 10262:2019, Cl. 6.2.3, Table 6 (PDF p. 9)"
    elif methodology == "mass_concrete":
        tbl = adata["mass_concrete_non_air_entrained"]["values_by_msa_mm"]
        key = str(int(round(msa_mm)))
        ref = "IS 10262:2019, Cl. 9.3, Table 11 (PDF p. 15)"
    else:
        tbl = adata["ordinary_and_standard_concrete"]["values_by_msa_mm"]
        key = str(int(round(msa_mm)))
        ref = "IS 10262:2019, Cl. 5.2, Table 3 (PDF p. 5)"

    if key not in tbl:
        warnings.append(f"MSA {msa_mm} mm is not listed in {ref}.")
        return None, ref, warnings
    return float(tbl[key]), ref, warnings


def get_coarse_aggregate_volume_fraction(
    msa_mm: float,
    fine_zone: str,
    w_cm: float,
    methodology: str,
    is_pumpable: bool = False,
    pumpable_ca_reduction_pct: Optional[float] = None,
    hsc_apply_wc_slope: bool = True,
) -> tuple[Optional[float], Optional[float], Optional[float], str, list[str]]:
    """Compute reference and adjusted coarse aggregate volume fraction per unit volume of total aggregate.

    Returns (ref_ratio, wc_adjusted_ratio, final_ca_ratio, reference_str, warnings).
    """
    cdata = get_aggregate_data()["coarse_aggregate_volume_fraction"]
    warnings: list[str] = []

    if methodology == "high_strength":
        tbl_obj = cdata["high_strength_at_wcm_0_30"]
        tbl = tbl_obj["values_by_msa_mm"]
        w_ref = float(tbl_obj["reference_w_cm"])
        msa_key = f"{msa_mm:.1f}"
        ref = "IS 10262:2019, Cl. 6.2.7, Table 10 (PDF p. 12)"
        max_pump_red = 5.0
    elif methodology == "mass_concrete":
        tbl_obj = cdata["mass_concrete_at_wc_0_50"]
        tbl = tbl_obj["values_by_msa_mm"]
        w_ref = float(tbl_obj["reference_w_c"])
        msa_key = str(int(round(msa_mm)))
        ref = "IS 10262:2019, Cl. 9.7, Table 13 (PDF p. 16)"
        max_pump_red = 10.0
    else:
        tbl_obj = cdata["ordinary_and_standard_at_wc_0_50"]
        tbl = tbl_obj["values_by_msa_mm"]
        w_ref = float(tbl_obj["reference_w_c"])
        msa_key = str(int(round(msa_mm)))
        ref = "IS 10262:2019, Cl. 5.5, Table 5 (PDF p. 8)"
        max_pump_red = 10.0

    if msa_key not in tbl:
        warnings.append(f"MSA {msa_mm} mm is not tabulated in {ref}.")
        return None, None, None, ref, warnings

    zone_map = tbl[msa_key]
    if fine_zone not in zone_map:
        warnings.append(
            f"{fine_zone} is not tabulated for {msa_mm} mm MSA in {ref} (HSC Table 10 omits Zone IV)."
        )
        return None, None, None, ref, warnings

    p_ref = float(zone_map[fine_zone])

    if methodology == "high_strength":
        if hsc_apply_wc_slope:
            p_wc = p_ref + 0.2 * (w_ref - w_cm)
            warnings.append(
                "HSC Table 10 w/cm adjustment (0.2*(0.30 - w/cm)) applied per IS 10262:2019 Annex D-8 "
                "(not explicitly stated in Cl. 6.2.7 text)."
            )
        else:
            p_wc = p_ref
    else:
        p_wc = p_ref + 0.2 * (w_ref - w_cm)

    p_final = p_wc
    if is_pumpable:
        red = pumpable_ca_reduction_pct if pumpable_ca_reduction_pct is not None else max_pump_red
        if red > max_pump_red:
            warnings.append(
                f"Requested pumpability reduction ({red:.1f}%) exceeds IS 10262 recommended cap ({max_pump_red:.0f}%)."
            )
        p_final = p_wc * (1.0 - red / 100.0)

    # Clamp safely to (0, 1)
    p_final = max(0.05, min(0.95, p_final))
    return round(p_ref, 4), round(p_wc, 4), round(p_final, 4), ref, warnings


def check_mass_concrete_mortar_content(
    mortar_vol_m3: float,
    msa_mm: float,
    shape: str,
) -> tuple[Optional[bool], str]:
    """Check total mortar volume M_c against IS 10262:2019 Table 15 (for 80 mm and 150 mm MSA)."""
    mdata = get_aggregate_data()["mass_concrete_mortar_content_check"]["suggested_mortar_volume_m3"]
    is_rounded = shape.strip().lower() == "rounded gravel"
    shape_key = "rounded" if is_rounded else "crushed"
    if abs(msa_mm - 150.0) < 1e-6:
        key = f"150_{shape_key}"
    elif abs(msa_mm - 80.0) < 1e-6:
        key = f"80_{shape_key}"
    else:
        return None, "Mortar content check (Table 15) applies only to 80 mm and 150 mm MSA."

    target = float(mdata[key]["target"])
    tol = float(mdata[key]["tolerance"])
    ok = (target - tol - 1e-4) <= mortar_vol_m3 <= (target + tol + 1e-4)
    note = (
        f"Mortar volume M_c = {mortar_vol_m3:.3f} m3 vs Table 15 target {target:.2f} +/- {tol:.2f} m3 "
        f"({'OK' if ok else 'Out of recommended range'}) [IS 10262:2019 Cl. 9.10, Table 15, PDF p. 17]."
    )
    return ok, note
