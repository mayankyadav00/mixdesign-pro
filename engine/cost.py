"""Material cost estimation module (INR per cubic metre of concrete)."""

from __future__ import annotations

from engine.models import MixDesignInput


def calculate_mix_cost(
    inputs: MixDesignInput,
    cement_kg: float,
    fly_ash_kg: float,
    ggbs_kg: float,
    silica_fume_kg: float,
    water_kg: float,
    fine_agg_ssd_kg: float,
    coarse_agg_ssd_kg: float,
    admixture_kg: float,
) -> tuple[float, dict[str, float]]:
    """Compute itemized and total material cost per m3 of SSD mix proportions."""
    breakdown = {
        "Cement": round(cement_kg * inputs.price_cement_per_kg, 2),
        "Fly Ash": round(fly_ash_kg * inputs.price_fly_ash_per_kg, 2),
        "GGBS": round(ggbs_kg * inputs.price_ggbs_per_kg, 2),
        "Silica Fume": round(silica_fume_kg * inputs.price_silica_fume_per_kg, 2),
        "Water": round(water_kg * inputs.price_water_per_kg, 2),
        "Fine Aggregate": round(fine_agg_ssd_kg * inputs.price_fine_aggregate_per_kg, 2),
        "Coarse Aggregate": round(coarse_agg_ssd_kg * inputs.price_coarse_aggregate_per_kg, 2),
        "Chemical Admixture": round(admixture_kg * inputs.price_admixture_per_kg, 2),
    }
    total = round(sum(breakdown.values()), 2)
    return total, breakdown
