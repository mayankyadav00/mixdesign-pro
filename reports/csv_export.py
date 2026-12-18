"""CSV export helpers for single mixes and multi-mix comparisons."""

from __future__ import annotations

import csv
from io import StringIO

from engine.models import MixDesignResult


def generate_csv_bytes(results: list[MixDesignResult]) -> bytes:
    """Export one or more MixDesignResult records as UTF-8 CSV bytes."""
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Project",
            "Mix Name",
            "Methodology",
            "Grade",
            "Exposure",
            "Concrete Type",
            "Target Strength (MPa)",
            "Final w/cm",
            "Cement (kg/m3)",
            "Fly Ash (kg/m3)",
            "GGBS (kg/m3)",
            "Silica Fume (kg/m3)",
            "Water SSD (kg/m3)",
            "Admixture Water (kg/m3)",
            "Batching Water SSD (kg/m3)",
            "Fine Agg SSD (kg/m3)",
            "Coarse Agg SSD (kg/m3)",
            "Admixture (kg/m3)",
            "Mix Ratio (Binder:FA:CA)",
            "Cost (INR/m3)",
            "Embodied Carbon (kgCO2e/m3)",
            "Mathematical Validity",
            "Code Limits Status",
            "Material Suitability Status",
            "Lab Validation Status",
            "Overall Durability Status",
        ]
    )
    for res in results:
        writer.writerow(
            [
                res.inputs.project_name,
                res.inputs.mix_name,
                res.inputs.methodology,
                res.inputs.grade,
                res.inputs.exposure,
                res.inputs.concrete_type,
                res.target_mean_strength_mpa,
                res.final_w_cm,
                res.cement_kg_m3,
                res.fly_ash_kg_m3,
                res.ggbs_kg_m3,
                res.silica_fume_kg_m3,
                res.water_net_ssd_kg_m3,
                res.admixture_water_kg_m3,
                res.batching_water_ssd_kg_m3,
                res.fine_aggregate_ssd_kg_m3,
                res.coarse_aggregate_ssd_kg_m3,
                res.admixture_kg_m3,
                res.mix_ratio_by_mass,
                res.total_cost_inr_per_m3,
                res.total_carbon_kgco2e_per_m3,
                res.mathematical_validity_status,
                res.code_compliance_status,
                res.material_suitability_status,
                res.lab_validation_status,
                res.durability.overall_status if res.durability else "Fail",
            ]
        )
    return buf.getvalue().encode("utf-8")
