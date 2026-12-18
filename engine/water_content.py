"""Mixing water content selection and adjustments per IS 10262:2019."""

from __future__ import annotations

from typing import Optional

from engine.knowledge_base import get_water_data


def get_base_water_content(
    msa_mm: float,
    methodology: str,
    air_entrained: bool = False,
) -> tuple[Optional[float], str, list[str]]:
    """Return 50 mm slump angular SSD coarse aggregate water content (kg/m3)."""
    wdata = get_water_data()["base_water_content_50mm_slump"]
    warnings: list[str] = []
    msa_str_int = str(int(round(msa_mm)))

    if methodology == "high_strength":
        table = wdata["high_strength_concrete"]["values_by_msa_mm"]
        key = f"{msa_mm:.1f}"
        if key not in table:
            warnings.append(
                f"MSA {msa_mm} mm is not tabulated in IS 10262:2019 Table 7 (valid: 10.0, 12.5, 20.0 mm)."
            )
            return None, "IS 10262:2019, Cl. 6.2.4, Table 7 (PDF p. 10)", warnings
        return float(table[key]), "IS 10262:2019, Cl. 6.2.4, Table 7 (PDF p. 10)", warnings

    if methodology == "mass_concrete":
        table = wdata["mass_concrete_non_air_entrained"]["values_by_msa_mm"]
        if msa_str_int not in table:
            warnings.append(
                f"MSA {msa_mm} mm is not tabulated in IS 10262:2019 Table 12 (valid: 40, 80, 150 mm)."
            )
            return None, "IS 10262:2019, Cl. 9.4, Table 12 (PDF p. 15)", warnings
        val = float(table[msa_str_int])
        if air_entrained:
            val -= float(wdata["mass_concrete_non_air_entrained"]["air_entrained_reduction_kg_per_m3"])
        return val, "IS 10262:2019, Cl. 9.4, Table 12 & Note 1 (PDF p. 15)", warnings

    # Ordinary / standard
    table = wdata["ordinary_and_standard_concrete"]["values_by_msa_mm"]
    if msa_str_int not in table:
        warnings.append(
            f"MSA {msa_mm} mm is not tabulated in IS 10262:2019 Table 4 (valid: 10, 20, 40 mm)."
        )
        return None, "IS 10262:2019, Cl. 5.3, Table 4 (PDF p. 7)", warnings
    return float(table[msa_str_int]), "IS 10262:2019, Cl. 5.3, Table 4 (PDF p. 7)", warnings


def get_shape_water_reduction(
    shape: str,
    msa_mm: float,
    methodology: str,
) -> tuple[float, str, list[str]]:
    """Return aggregate shape water reduction (kg/m3) relative to angular CA at 50 mm slump."""
    sdata = get_water_data()["aggregate_shape_water_adjustments"]
    warnings: list[str] = []
    shape_norm = shape.strip().lower()

    if methodology == "high_strength":
        if shape_norm != "angular":
            warnings.append(
                "IS 10262:2019 Cl. 6.2.4 does not specify fixed shape-based water deductions for High Strength Concrete; "
                "0 kg/m3 reduction assumed pending laboratory trial."
            )
        return 0.0, "IS 10262:2019, Cl. 6.2.4 (PDF p. 10)", warnings

    if methodology == "mass_concrete":
        if shape_norm == "angular":
            return 0.0, "IS 10262:2019, Cl. 9.4 (PDF p. 15)", warnings
        if shape_norm == "rounded gravel":
            rmap = sdata["mass_concrete"]["rounded_gravel_reductions_by_msa_mm"]
            key = str(int(round(msa_mm)))
            if key in rmap:
                return float(rmap[key]), "IS 10262:2019, Cl. 9.4 (PDF p. 15)", warnings
        warnings.append(
            f"Mass concrete Cl. 9.4 does not tabulate shape reduction for '{shape}' at {msa_mm:g} mm MSA; "
            "0 kg/m3 reduction applied pending trials."
        )
        return 0.0, "IS 10262:2019, Cl. 9.4 (PDF p. 15)", warnings

    # Ordinary / Standard
    ord_map = {
        "angular": "angular",
        "sub-angular": "sub_angular",
        "gravel with some crushed particles": "gravel_with_some_crushed_particles",
        "rounded gravel": "rounded_gravel",
    }
    key = ord_map.get(shape_norm, "angular")
    val = float(sdata["ordinary_and_standard_concrete"]["reductions"][key])
    return val, "IS 10262:2019, Cl. 5.3 (PDF p. 7)", warnings


def compute_net_mixing_water(
    base_water_50mm: float,
    shape_reduction_kg: float,
    target_slump_mm: float,
    admixture_water_reduction_pct: float,
    round_bis_style: bool = True,
) -> tuple[float, float, float]:
    """Apply shape, slump (+/-3% per 25 mm), and admixture water reduction.

    Returns (water_after_shape, water_after_slump, net_water_kg_m3).
    """
    w_shape = base_water_50mm - shape_reduction_kg
    slump_factor = 1.0 + 0.03 * ((target_slump_mm - 50.0) / 25.0)
    w_slump = w_shape * slump_factor
    w_net_raw = w_slump * (1.0 - admixture_water_reduction_pct / 100.0)
    w_net = float(round(w_net_raw)) if round_bis_style else float(round(w_net_raw, 2))
    return w_shape, w_slump, w_net
