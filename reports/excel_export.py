"""Structured Excel (.xlsx) workbook exporter using OpenPyXL."""

from __future__ import annotations

from io import BytesIO
from typing import Optional

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from engine.models import MixDesignResult


HEADER_FILL = PatternFill(start_color="0F766E", end_color="0F766E", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)
SUBHEADER_FONT = Font(bold=True, color="1E293B")


def _style_header_row(ws, row_idx: int = 1) -> None:
    for cell in ws[row_idx]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(vertical="center", wrap_text=True)


def _autofit_columns(ws) -> None:
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val = str(cell.value or "")
            max_len = max(max_len, min(len(val), 52))
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)


def generate_excel_bytes(
    result: MixDesignResult,
    comparison_results: Optional[list[MixDesignResult]] = None,
) -> bytes:
    """Create a 5-sheet Excel workbook: Inputs, Calculations, Results, Cost Estimation, Comparison."""
    wb = Workbook()

    # 1. Inputs
    ws_in = wb.active
    ws_in.title = "Inputs"
    ws_in.append(["Parameter", "Value", "Units / Notes"])
    _style_header_row(ws_in)
    for k, v in result.inputs.to_dict().items():
        ws_in.append([k, str(v), ""])
    _autofit_columns(ws_in)

    # 2. Calculations
    ws_calc = wb.create_sheet("Calculations")
    ws_calc.append(["Step", "Title", "Formula", "Substituted", "Result", "Units", "Code Reference", "Classification"])
    _style_header_row(ws_calc)
    for st in result.calculation_steps:
        ws_calc.append(
            [
                st.step_number,
                st.title,
                st.formula,
                st.substituted,
                st.result_display,
                st.units,
                st.code_reference,
                st.rule_classification,
            ]
        )
    _autofit_columns(ws_calc)

    # 3. Results & Durability
    ws_res = wb.create_sheet("Results")
    ws_res.append(["Ingredient / Metric", "SSD Value", "Site-Adjusted Value", "Absolute Volume (m3)", "Units"])
    _style_header_row(ws_res)
    rows = [
        ("Target Mean Strength f'_ck", result.target_mean_strength_mpa, "—", "—", "N/mm2"),
        ("Final Free w/cm", result.final_w_cm, "—", "—", "ratio"),
        ("Cement (OPC/Blended)", result.cement_kg_m3, result.cement_kg_m3, result.volumes_m3.get("Cement", 0), "kg/m3"),
        ("Fly Ash", result.fly_ash_kg_m3, result.fly_ash_kg_m3, result.volumes_m3.get("Fly Ash", 0), "kg/m3"),
        ("GGBS", result.ggbs_kg_m3, result.ggbs_kg_m3, result.volumes_m3.get("GGBS", 0), "kg/m3"),
        ("Silica Fume", result.silica_fume_kg_m3, result.silica_fume_kg_m3, result.volumes_m3.get("Silica Fume", 0), "kg/m3"),
        ("Water (Total Paste Net)", result.water_net_ssd_kg_m3, result.water_to_add_site_kg_m3, result.volumes_m3.get("Water", 0), "kg/m3"),
        ("Water from Liquid Admixture", result.admixture_water_kg_m3, result.admixture_water_kg_m3, "Included in Admix", "kg/m3"),
        ("Added Batching Water (SSD)", result.batching_water_ssd_kg_m3, result.water_to_add_site_kg_m3, result.volumes_m3.get("Water", 0), "kg/m3"),
        ("Fine Aggregate", result.fine_aggregate_ssd_kg_m3, result.fine_aggregate_site_kg_m3, result.volumes_m3.get("Fine Aggregate", 0), "kg/m3"),
        ("Coarse Aggregate", result.coarse_aggregate_ssd_kg_m3, result.coarse_aggregate_site_kg_m3, result.volumes_m3.get("Coarse Aggregate", 0), "kg/m3"),
        ("Chemical Admixture", result.admixture_kg_m3, result.admixture_kg_m3, result.volumes_m3.get("Chemical Admixture", 0), "kg/m3"),
        ("Entrapped Air", result.entrapped_air_pct, "—", result.volumes_m3.get("Entrapped Air", 0), "% / m3"),
        ("Total Volume Balance", result.total_volume_m3, "—", result.volume_balance_error_m3, "m3"),
        ("Mix Proportion Ratio", result.mix_ratio_by_mass, "—", "—", "by mass"),
    ]
    for r in rows:
        ws_res.append(list(r))

    ws_res.append([])
    ws_res.append(["Assessment Pillar", "Status", "Details", "", ""])
    _style_header_row(ws_res, ws_res.max_row)
    ws_res.append(["Mathematical Validity", result.mathematical_validity_status, "Volume balance & non-negative water", "", ""])
    ws_res.append(["Code-Limit Checks", result.code_compliance_status, "IS 456 Tables 4/5/6, Cl. 8.2.4.2, Cl. 10.3.3 (full precision)", "", ""])
    ws_res.append(["Material Suitability", result.material_suitability_status, "SCM bands, Zone IV, and external standard boundaries", "", ""])
    ws_res.append(["Lab Strength Validation", "Verification Required", result.lab_validation_status, "", ""])

    ws_res.append([])
    ws_res.append(["Durability & Suitability Check", "Calculated", "Permissible Limit", "Status", "Code Reference"])
    start_dur = ws_res.max_row
    _style_header_row(ws_res, start_dur)
    if result.durability:
        for chk in result.durability.checks:
            ws_res.append([chk.check_name, chk.calculated_value, chk.permissible_limit, chk.status, chk.code_reference])
    _autofit_columns(ws_res)

    # 4. Cost Estimation & Carbon
    ws_cost = wb.create_sheet("Cost & Carbon")
    ws_cost.append(["Material", "SSD Mass (kg/m3)", "Cost (INR/m3)", "Embodied Carbon (kgCO2e/m3)"])
    _style_header_row(ws_cost)
    mass_map = {
        "Cement": result.cement_kg_m3,
        "Fly Ash": result.fly_ash_kg_m3,
        "GGBS": result.ggbs_kg_m3,
        "Silica Fume": result.silica_fume_kg_m3,
        "Water": result.batching_water_ssd_kg_m3,
        "Fine Aggregate": result.fine_aggregate_ssd_kg_m3,
        "Coarse Aggregate": result.coarse_aggregate_ssd_kg_m3,
        "Chemical Admixture": result.admixture_kg_m3,
    }
    for mat, mass_val in mass_map.items():
        ws_cost.append([mat, mass_val, result.cost_breakdown_inr.get(mat, 0.0), result.carbon_breakdown_kgco2e.get(mat, 0.0)])
    ws_cost.append(["TOTAL", result.fresh_density_ssd_kg_m3, result.total_cost_inr_per_m3, result.total_carbon_kgco2e_per_m3])
    ws_cost.append([])
    ws_cost.append(["Note", "Default unit prices and cradle-to-gate carbon factors are illustrative regional estimates unless replaced with project-specific BOQ/EPD inputs.", "", ""])
    _autofit_columns(ws_cost)

    # 5. Comparisons
    ws_cmp = wb.create_sheet("Comparisons")
    comp_list = comparison_results if comparison_results else [result]
    ws_cmp.append(
        [
            "Mix Name",
            "Grade",
            "Exposure",
            "w/cm",
            "Cement (kg/m3)",
            "Fly Ash (kg/m3)",
            "GGBS (kg/m3)",
            "Water (kg/m3)",
            "FA SSD (kg/m3)",
            "CA SSD (kg/m3)",
            "Admixture (kg/m3)",
            "Cost (INR/m3)",
            "Carbon (kgCO2e/m3)",
            "Math Validity",
            "Code Limits",
            "Material Suitability",
            "Lab Validation",
            "Overall Durability Status",
        ]
    )
    _style_header_row(ws_cmp)
    for item in comp_list:
        ws_cmp.append(
            [
                item.inputs.mix_name,
                item.inputs.grade,
                item.inputs.exposure,
                item.final_w_cm,
                item.cement_kg_m3,
                item.fly_ash_kg_m3,
                item.ggbs_kg_m3,
                item.water_net_ssd_kg_m3,
                item.fine_aggregate_ssd_kg_m3,
                item.coarse_aggregate_ssd_kg_m3,
                item.admixture_kg_m3,
                item.total_cost_inr_per_m3,
                item.total_carbon_kgco2e_per_m3,
                item.mathematical_validity_status,
                item.code_compliance_status,
                item.material_suitability_status,
                "Required (Trials 1-4)",
                item.durability.overall_status if item.durability else "Fail",
            ]
        )
    _autofit_columns(ws_cmp)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()
