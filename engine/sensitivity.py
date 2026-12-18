"""One-at-a-time parametric sensitivity analysis for mix quantities, cost, and carbon."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from engine.mix_design import calculate_mix_design
from engine.models import MixDesignInput


def run_sensitivity_sweep(
    base_input: MixDesignInput,
    parameter: str,
    values: list[float] | np.ndarray,
) -> pd.DataFrame:
    """Sweep a single design parameter and record mix, cost, carbon, and compliance outputs."""
    rows: list[dict[str, object]] = []
    for val in values:
        v = float(val)
        if parameter == "w_c_ratio":
            cand = replace(base_input, manual_w_c_override=round(v, 3), round_intermediate_bis_style=False)
        elif parameter == "slump_mm":
            cand = replace(base_input, required_slump_mm=round(v, 1), round_intermediate_bis_style=False)
        elif parameter == "cement_price":
            cand = replace(base_input, price_cement_per_kg=round(v, 2))
        elif parameter == "fly_ash_pct":
            if v + base_input.ggbs_pct + base_input.silica_fume_pct >= 95.0:
                continue
            cand = replace(base_input, fly_ash_pct=round(v, 1), round_intermediate_bis_style=False)
        elif parameter == "ggbs_pct":
            if base_input.fly_ash_pct + v + base_input.silica_fume_pct >= 95.0:
                continue
            cand = replace(base_input, ggbs_pct=round(v, 1), round_intermediate_bis_style=False)
        elif parameter == "admixture_water_reduction_pct":
            cand = replace(
                base_input,
                admixture_water_reduction_pct=round(v, 1),
                admixture_type="Superplasticizer - Normal"
                if base_input.admixture_type == "None" and v > 0
                else base_input.admixture_type,
                round_intermediate_bis_style=False,
            )
        else:
            raise ValueError(f"Unsupported sensitivity parameter: {parameter}")

        res = calculate_mix_design(cand)
        if not res.is_valid:
            continue
        rows.append(
            {
                "parameter_value": round(v, 3),
                "w_cm": res.final_w_cm,
                "cement_kg_m3": res.cement_kg_m3,
                "fly_ash_kg_m3": res.fly_ash_kg_m3,
                "ggbs_kg_m3": res.ggbs_kg_m3,
                "total_binder_kg_m3": res.total_cementitious_kg_m3,
                "water_kg_m3": res.water_net_ssd_kg_m3,
                "fine_aggregate_kg_m3": res.fine_aggregate_ssd_kg_m3,
                "coarse_aggregate_kg_m3": res.coarse_aggregate_ssd_kg_m3,
                "cost_inr_per_m3": res.total_cost_inr_per_m3,
                "carbon_kgco2e_per_m3": res.total_carbon_kgco2e_per_m3,
                "compliance_status": res.durability.overall_status if res.durability else "Fail",
            }
        )
    return pd.DataFrame(rows)
