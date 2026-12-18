"""Embodied carbon estimation module (kgCO2e per cubic metre of concrete)."""

from __future__ import annotations

from engine.models import MixDesignInput


def calculate_embodied_carbon(
    inputs: MixDesignInput,
    cement_kg: float,
    fly_ash_kg: float,
    ggbs_kg: float,
    silica_fume_kg: float,
    water_kg: float,
    fine_agg_ssd_kg: float,
    coarse_agg_ssd_kg: float,
    admixture_kg: float,
) -> tuple[float, dict[str, float], float]:
    """Compute itemized, total embodied carbon (kgCO2e/m3), and binder carbon intensity."""
    breakdown = {
        "Cement": round(cement_kg * inputs.carbon_cement_per_kg, 2),
        "Fly Ash": round(fly_ash_kg * inputs.carbon_fly_ash_per_kg, 2),
        "GGBS": round(ggbs_kg * inputs.carbon_ggbs_per_kg, 2),
        "Silica Fume": round(silica_fume_kg * inputs.carbon_silica_fume_per_kg, 2),
        "Water": round(water_kg * inputs.carbon_water_per_kg, 3),
        "Fine Aggregate": round(fine_agg_ssd_kg * inputs.carbon_fine_aggregate_per_kg, 2),
        "Coarse Aggregate": round(coarse_agg_ssd_kg * inputs.carbon_coarse_aggregate_per_kg, 2),
        "Chemical Admixture": round(admixture_kg * inputs.carbon_admixture_per_kg, 2),
    }
    total = round(sum(breakdown.values()), 2)
    total_binder = cement_kg + fly_ash_kg + ggbs_kg + silica_fume_kg
    binder_intensity = round(total / total_binder, 4) if total_binder > 0 else 0.0
    return total, breakdown, binder_intensity
