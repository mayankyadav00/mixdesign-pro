"""Strength parameters, standard deviation, and w/c selection per IS 10262:2019 & IS 456:2000."""

from __future__ import annotations

from typing import Optional

import numpy as np

from engine.knowledge_base import get_strength_data


def get_grade_characteristic_strength(grade: str) -> Optional[float]:
    """Return characteristic 28-day cube strength (N/mm2) for a grade like 'M40'."""
    data = get_strength_data()["concrete_grades"]["groups"]
    normalized = grade.strip().upper().replace(" ", "")
    for group_list in data.values():
        for entry in group_list:
            if entry["grade"].upper() == normalized:
                return float(entry["f_ck"])
    return None


def list_supported_grades() -> list[str]:
    """Return all concrete grades listed in IS 456:2000 Table 2 (M10 to M80)."""
    data = get_strength_data()["concrete_grades"]["groups"]
    grades: list[str] = []
    for group_list in data.values():
        for entry in group_list:
            grades.append(entry["grade"])
    return grades


def get_x_factor(f_ck_mpa: float) -> tuple[float, str]:
    """Return grade-dependent X factor (N/mm2) from IS 10262:2019 Table 1."""
    table = get_strength_data()["target_mean_strength"]["x_factor_table"]["values_n_per_mm2"]
    if f_ck_mpa <= 15.0:
        val = float(table["M15"])
    elif f_ck_mpa <= 25.0:
        val = float(table["M25"])
    elif f_ck_mpa <= 60.0:
        val = float(table["M60"])
    else:
        val = float(table["M65_and_above"])
    return val, "IS 10262:2019, Cl. 4.2, Table 1 (PDF p. 5)"


def get_assumed_std_dev(f_ck_mpa: float, site_control: str = "Good") -> tuple[float, str]:
    """Return assumed standard deviation S (N/mm2) from IS 10262:2019 Table 2."""
    sd_data = get_strength_data()["standard_deviation"]["assumed_standard_deviation"]
    table = sd_data["good_site_control"]
    if f_ck_mpa <= 15.0:
        base_s = float(table["M15"])
    elif f_ck_mpa <= 25.0:
        base_s = float(table["M25"])
    elif f_ck_mpa <= 60.0:
        base_s = float(table["M60"])
    else:
        base_s = float(table["M80"])

    if site_control.lower() == "fair":
        base_s += float(sd_data["fair_site_control_increment"])
    return base_s, "IS 10262:2019, Cl. 4.2.1.3, Table 2 & Note 1 (PDF p. 5)"


def calculate_sample_std_dev(samples_mpa: list[float]) -> tuple[float, str]:
    """Calculate sample standard deviation using n >= 30 consecutive test results."""
    if len(samples_mpa) < 30:
        raise ValueError(
            f"At least 30 test results are required for sample standard deviation (got {len(samples_mpa)})."
        )
    arr = np.asarray(samples_mpa, dtype=float)
    std_val = float(np.std(arr, ddof=1))
    return std_val, "IS 10262:2019, Cl. 4.2.1.1 & 4.2.1.2.1 (PDF p. 4)"


def calculate_target_mean_strength(
    f_ck_mpa: float,
    std_dev_s: float,
    x_factor: float,
    methodology: str = "ordinary_standard",
    msa_mm: float = 20.0,
) -> tuple[float, Optional[float], str]:
    """Compute target mean compressive strength and optional wet-sieved mass cube target.

    Returns (f'_ck_for_wc, f'_ck_cube_wet_sieved_or_None, governing_equation_note).
    """
    eq1 = f_ck_mpa + 1.65 * std_dev_s
    eq2 = f_ck_mpa + x_factor
    f_ck_prime = max(eq1, eq2)
    governing = "f_ck + 1.65*S" if eq1 >= eq2 else "f_ck + X"

    cube_target: Optional[float] = None
    if methodology == "mass_concrete":
        ws = get_strength_data()["target_mean_strength"]["mass_concrete_wet_sieving_adjustment"]["multipliers"]
        if abs(msa_mm - 80.0) < 1e-6:
            cube_target = f_ck_prime * float(ws["msa_80_mm"])
        elif abs(msa_mm - 150.0) < 1e-6:
            cube_target = f_ck_prime * float(ws["msa_150_mm"])

    return f_ck_prime, cube_target, governing


def select_fig1_curve_key(
    cement_type: str,
    cement_28d_strength_mpa: Optional[float] = None,
) -> tuple[Optional[str], list[str], str]:
    """Map cement type or measured 28-day cement strength to IS 10262:2019 Fig. 1 curve."""
    notes: list[str] = []
    if cement_28d_strength_mpa is not None and cement_28d_strength_mpa > 0:
        if cement_28d_strength_mpa < 33.0:
            notes.append(
                f"Measured 28-day cement strength ({cement_28d_strength_mpa} N/mm2) is below 33 N/mm2; "
                "not covered by IS 10262:2019 Fig. 1."
            )
            return None, notes, "IS 10262:2019, Cl. 5.1, Fig. 1 (PDF p. 6)"
        if cement_28d_strength_mpa < 43.0:
            return "curve_1", notes, "IS 10262:2019, Fig. 1 Curve 1 (33 to <43 N/mm2, PDF p. 6)"
        if cement_28d_strength_mpa < 53.0:
            return "curve_2", notes, "IS 10262:2019, Fig. 1 Curve 2 (43 to <53 N/mm2, PDF p. 6)"
        return "curve_3", notes, "IS 10262:2019, Fig. 1 Curve 3 (>=53 N/mm2, PDF p. 6)"

    ctype = cement_type.strip().upper()
    if ctype == "OPC 33":
        return "curve_1", notes, "IS 10262:2019, Fig. 1 Note 1, Curve 1 (OPC 33 default, PDF p. 6)"
    if ctype == "OPC 43":
        return "curve_2", notes, "IS 10262:2019, Fig. 1 Note 1, Curve 2 (OPC 43 default, PDF p. 6)"
    if ctype == "OPC 53":
        return "curve_3", notes, "IS 10262:2019, Fig. 1 Note 1, Curve 3 (OPC 53 default, PDF p. 6)"
    if ctype in ("PPC", "PSC"):
        notes.append(
            f"Actual 28-day strength for {ctype} not provided; Curve 2 assumed per IS 10262:2019 Fig. 1 Note 2."
        )
        return "curve_2", notes, f"IS 10262:2019, Fig. 1 Note 2, Curve 2 ({ctype} fallback, PDF p. 6)"

    notes.append(
        f"Cement type '{cement_type}' does not have a default strength-w/c curve in IS 10262:2019 Fig. 1. "
        "Provide measured 28-day cement strength or enter a laboratory w/c ratio."
    )
    return None, notes, "IS 10262:2019, Cl. 5.1, Fig. 1 (PDF p. 6)"


def interpolate_wc_from_fig1(
    target_strength_mpa: float,
    curve_key: str,
) -> tuple[Optional[float], list[str]]:
    """Inverse piecewise-linear interpolation on digitized IS 10262:2019 Fig. 1 curve."""
    fig1 = get_strength_data()["water_cement_ratio_selection"]["ordinary_standard_and_mass_concrete_curves"]
    points = fig1["digitized_points_0_01_grid"]
    col_map = {"curve_1": "curve_1_mpa", "curve_2": "curve_2_mpa", "curve_3": "curve_3_mpa"}
    col = col_map[curve_key]

    wcs = np.array([float(p["w_c"]) for p in points], dtype=float)
    strengths = np.array([float(p[col]) for p in points], dtype=float)

    # Strengths decrease monotonically as w/c increases; reverse for np.interp
    s_asc = strengths[::-1]
    wc_desc = wcs[::-1]

    min_s, max_s = float(s_asc[0]), float(s_asc[-1])
    warnings: list[str] = []
    if target_strength_mpa < min_s or target_strength_mpa > max_s:
        warnings.append(
            f"Target mean strength {target_strength_mpa:.2f} N/mm2 falls outside {curve_key} valid range "
            f"[{min_s:.2f}, {max_s:.2f}] N/mm2 (w/c 0.25-0.65) in IS 10262:2019 Fig. 1. "
            "No silent extrapolation performed; manual w/c or trial curve required."
        )
        return None, warnings

    wc_val = float(np.interp(target_strength_mpa, s_asc, wc_desc))
    warnings.append(
        "w/c derived via piecewise-linear interpolation on pixel-digitized IS 10262:2019 Fig. 1 "
        "(subject to +/-0.01 graphical reading tolerance; confirm by laboratory trials)."
    )
    return round(wc_val, 3), warnings


def select_wc_from_hsc_table8(
    target_strength_mpa: float,
    msa_mm: float,
    mode: str = "step_up",
) -> tuple[Optional[float], list[str], str]:
    """Select w/cm for High Strength Concrete (M65+) from IS 10262:2019 Table 8."""
    t8 = get_strength_data()["water_cement_ratio_selection"]["high_strength_concrete_w_cm_table"]
    rows = t8["table_values"]
    warnings: list[str] = []
    ref = "IS 10262:2019, Cl. 6.2.5, Table 8 (PDF p. 11)"

    msa_col_map = {10.0: "w_cm_10mm", 12.5: "w_cm_12_5mm", 20.0: "w_cm_20mm"}
    if msa_mm not in msa_col_map:
        warnings.append(
            f"MSA {msa_mm} mm is not listed in IS 10262:2019 Table 8 (valid: 10.0, 12.5, 20.0 mm)."
        )
        return None, warnings, ref

    col = msa_col_map[msa_mm]
    targets = np.array([float(r["target_strength_mpa"]) for r in rows], dtype=float)
    wcms = np.array([float(r[col]) for r in rows], dtype=float)

    if target_strength_mpa > float(targets[-1]):
        warnings.append(
            f"Target strength {target_strength_mpa:.2f} N/mm2 exceeds IS 10262:2019 Table 8 upper limit (100 N/mm2)."
        )
        return None, warnings, ref
    if target_strength_mpa < float(targets[0]):
        warnings.append(
            f"Target strength {target_strength_mpa:.2f} N/mm2 is below IS 10262:2019 Table 8 minimum (70 N/mm2)."
        )
        return None, warnings, ref

    if mode == "linear":
        val = float(np.interp(target_strength_mpa, targets, wcms))
        warnings.append("Linear interpolation applied between Table 8 target strength rows.")
        return round(val, 3), warnings, ref

    # Default 'step_up' matches BIS Annex D-5 (79.9 MPa -> 80 MPa row -> 0.29)
    for t, w in zip(targets, wcms):
        if t >= target_strength_mpa - 1e-9:
            return float(w), warnings, ref
    return float(wcms[-1]), warnings, ref
