"""Professional PDF engineering report generator using ReportLab."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO

from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.shapes import Drawing, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from engine.models import MixDesignResult


TEAL = colors.HexColor("#0F766E")
SLATE = colors.HexColor("#1E293B")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
PASS_BG = colors.HexColor("#DCFCE7")
FAIL_BG = colors.HexColor("#FEE2E2")
WARN_BG = colors.HexColor("#FEF3C7")


def _build_mass_volume_chart(result: MixDesignResult) -> Drawing:
    """Create a native ReportLab vector bar chart of SSD mix masses."""
    drawing = Drawing(460, 175)
    drawing.add(String(10, 160, "SSD Mix Ingredient Masses (kg/m3)", fontSize=10, fillColor=SLATE))

    labels = ["OPC", "Fly Ash", "GGBS", "SF", "Water", "FA", "CA"]
    values = [
        result.cement_kg_m3,
        result.fly_ash_kg_m3,
        result.ggbs_kg_m3,
        result.silica_fume_kg_m3,
        result.water_net_ssd_kg_m3,
        result.fine_aggregate_ssd_kg_m3,
        result.coarse_aggregate_ssd_kg_m3,
    ]
    bc = VerticalBarChart()
    bc.x = 40
    bc.y = 25
    bc.height = 120
    bc.width = 400
    bc.data = [values]
    bc.categoryAxis.categoryNames = labels
    bc.categoryAxis.labels.fontSize = 8
    bc.valueAxis.valueMin = 0
    bc.valueAxis.labels.fontSize = 8
    bc.bars[0].fillColor = TEAL
    bc.barLabelFormat = "%.0f"
    bc.barLabels.nudge = 5
    bc.barLabels.fontSize = 7
    drawing.add(bc)
    return drawing


def _styled_table(data: list[list[str]], col_widths: list[float], header_bg=SLATE) -> Table:
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), header_bg),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return tbl


def generate_mix_pdf_bytes(result: MixDesignResult) -> bytes:
    """Render a comprehensive technical mix design PDF report and return raw bytes."""
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=16 * mm,
        rightMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"MixDesign Pro Report - {result.inputs.project_name}",
    )

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=16, textColor=SLATE, spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11, textColor=TEAL, spaceBefore=10, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=8.5, leading=11.5, textColor=SLATE)
    small = ParagraphStyle("Small", parent=styles["BodyText"], fontSize=7.5, leading=10, textColor=colors.HexColor("#475569"))

    inp = result.inputs
    story: list[object] = []

    # 1. Header & Project Details
    story.append(Paragraph("MixDesign Pro — Concrete Mix Design Technical Report", h1))
    story.append(
        Paragraph(
            f"<b>Project:</b> {inp.project_name} &nbsp;|&nbsp; <b>Mix:</b> {inp.mix_name} &nbsp;|&nbsp; "
            f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            body,
        )
    )
    story.append(Spacer(1, 4))
    story.append(Paragraph(f"<b>Engineering Notice:</b> {result.disclaimer}", small))
    story.append(Spacer(1, 6))

    # 2. Design Specifications & Material Properties
    story.append(Paragraph("1. Design Specifications & Material Properties", h2))
    spec_rows = [
        ["Parameter", "Value", "Parameter", "Value"],
        ["Grade / f_ck", f"{inp.grade} ({result.f_ck_mpa:g} N/mm2)", "Methodology", inp.methodology.replace("_", " ").title()],
        ["Exposure / Type", f"{inp.exposure} ({inp.concrete_type})", "Site Control", f"{inp.site_control} (S={result.std_dev_s_mpa:.2f} MPa)"],
        ["Cement Type & SG", f"{inp.cement_type} (G={inp.cement_sg})", "MSA & Shape", f"{inp.msa_mm:g} mm ({inp.coarse_aggregate_shape})"],
        ["Fine Agg Zone & SG", f"{inp.fine_aggregate_zone} (G={inp.fine_aggregate_sg})", "Coarse Agg SG", f"{inp.coarse_aggregate_sg}"],
        ["Slump / Pumping", f"{inp.required_slump_mm:g} mm / {'Pumpable' if inp.is_pumpable else 'Non-pumpable'}", "Admixture", f"{inp.admixture_type} ({inp.admixture_dosage_pct:g}%)"],
        ["SCM Replacement", f"FA {inp.fly_ash_pct:g}%, GGBS {inp.ggbs_pct:g}%, SF {inp.silica_fume_pct:g}%", "Moisture (CA/FA)", f"{inp.coarse_aggregate_moisture_pct:g}% / {inp.fine_aggregate_moisture_pct:g}% ({inp.aggregate_moisture_basis})"],
    ]
    story.append(_styled_table(spec_rows, [38 * mm, 51 * mm, 38 * mm, 51 * mm]))

    # 3. Engineering Methodology Summary
    story.append(Paragraph("2. Engineering Methodology", h2))
    story.append(
        Paragraph(
            "Proportioning follows IS 10262:2019 (Concrete Mix Proportioning — Guidelines) paired with "
            "IS 456:2000 (Plain and Reinforced Concrete — Code of Practice, incl. Amendments 1–3) durability "
            "limits. Target mean strength uses max(f_ck + 1.65S, f_ck + X); water-binder ratio is governed by "
            "the lesser of strength and exposure limits; ingredient masses satisfy 1.000 m3 absolute volume balance.",
            body,
        )
    )

    # 4. Final Mix Proportions
    story.append(Paragraph("3. Final Trial Mix Proportions (per 1 m3 of Concrete)", h2))
    prop_rows = [
        ["Ingredient", "SSD Mass (kg/m3)", "Site-Adjusted Mass (kg/m3)", "Absolute Volume (m3)"],
        ["Cement (OPC/Blended)", f"{result.cement_kg_m3:.2f}", f"{result.cement_kg_m3:.2f}", f"{result.volumes_m3.get('Cement', 0):.5f}"],
        ["Fly Ash", f"{result.fly_ash_kg_m3:.2f}", f"{result.fly_ash_kg_m3:.2f}", f"{result.volumes_m3.get('Fly Ash', 0):.5f}"],
        ["GGBS", f"{result.ggbs_kg_m3:.2f}", f"{result.ggbs_kg_m3:.2f}", f"{result.volumes_m3.get('GGBS', 0):.5f}"],
        ["Silica Fume", f"{result.silica_fume_kg_m3:.2f}", f"{result.silica_fume_kg_m3:.2f}", f"{result.volumes_m3.get('Silica Fume', 0):.5f}"],
        ["Water (Net Mixing Paste / Added)", f"{result.water_net_ssd_kg_m3:.2f} (Batch SSD: {result.batching_water_ssd_kg_m3:.2f})", f"{result.water_to_add_site_kg_m3:.2f} (Admix W: {result.admixture_water_kg_m3:.2f})", f"{result.volumes_m3.get('Water', 0):.5f}"],
        ["Fine Aggregate", f"{result.fine_aggregate_ssd_kg_m3:.2f}", f"{result.fine_aggregate_site_kg_m3:.2f} ({result.fa_moisture_state})", f"{result.volumes_m3.get('Fine Aggregate', 0):.5f}"],
        ["Coarse Aggregate", f"{result.coarse_aggregate_ssd_kg_m3:.2f}", f"{result.coarse_aggregate_site_kg_m3:.2f} ({result.ca_moisture_state})", f"{result.volumes_m3.get('Coarse Aggregate', 0):.5f}"],
        ["Chemical Admixture", f"{result.admixture_kg_m3:.2f}", f"{result.admixture_kg_m3:.2f}", f"{result.volumes_m3.get('Chemical Admixture', 0):.5f}"],
        ["Entrapped Air", "—", "—", f"{result.volumes_m3.get('Entrapped Air', 0):.5f}"],
        ["Total / Summary", f"Density: {result.fresh_density_ssd_kg_m3:.1f} kg/m3", f"Mix Ratio (B:FA:CA): {result.mix_ratio_by_mass}", f"Sum: {result.total_volume_m3:.5f} m3"],
    ]
    story.append(_styled_table(prop_rows, [45 * mm, 38 * mm, 55 * mm, 40 * mm], header_bg=TEAL))

    # 5. Chart
    story.append(Spacer(1, 6))
    story.append(_build_mass_volume_chart(result))

    # 6. Durability Compliance, Suitability & Validation
    story.append(Paragraph("4. Durability, Material Suitability & Validation Assessment (IS 456:2000 & IS 10262:2019)", h2))
    status_rows = [
        ["Assessment Pillar", "Status", "Engineering Interpretation"],
        ["1. Mathematical Validity", result.mathematical_validity_status, "Volume balance, finite physical inputs, and non-negative batch water verified."],
        ["2. Code-Limit Checks", result.code_compliance_status, "IS 456 Tables 4/5/6, Cl. 8.2.4.2, and Cl. 10.3.3 evaluated on full-precision final proportions."],
        ["3. Material Suitability", result.material_suitability_status, "SCM replacement bands, Zone IV aggregate, and external standard coverage checks."],
        ["4. Lab Strength Validation", "Verification Required", result.lab_validation_status],
    ]
    story.append(_styled_table(status_rows, [42 * mm, 36 * mm, 100 * mm]))
    story.append(Spacer(1, 5))
    if result.durability:
        story.append(Paragraph(f"<b>Overall Code & Suitability State:</b> {result.durability.overall_status}", body))
        dur_rows = [["Check", "Calculated", "Permissible Limit", "Code Reference", "Status"]]
        for chk in result.durability.checks:
            dur_rows.append(
                [
                    Paragraph(chk.check_name, small),
                    Paragraph(chk.calculated_value, small),
                    Paragraph(chk.permissible_limit, small),
                    Paragraph(chk.code_reference, small),
                    chk.status,
                ]
            )
        dur_tbl = _styled_table(dur_rows, [40 * mm, 28 * mm, 34 * mm, 50 * mm, 26 * mm])
        for row_idx, chk in enumerate(result.durability.checks, start=1):
            bg = PASS_BG if chk.status == "Pass" else (FAIL_BG if chk.status == "Fail" else WARN_BG)
            dur_tbl.setStyle(TableStyle([("BACKGROUND", (4, row_idx), (4, row_idx), bg)]))
        story.append(dur_tbl)

    # 7. Cost & Environmental Impact
    story.append(Paragraph("5. Cost & Embodied Carbon Estimation", h2))
    story.append(
        Paragraph(
            "<i>Note: Default unit material prices (INR/kg) and cradle-to-gate embodied carbon factors (kgCO2e/kg) are "
            "illustrative regional estimates for educational/planning comparison unless updated with project-specific "
            "BOQ quotes and certified Environmental Product Declarations (EPDs).</i>",
            small,
        )
    )
    story.append(Spacer(1, 3))
    cc_rows = [["Material", "Cost (INR/m3)", "Share (%)", "Embodied Carbon (kgCO2e/m3)", "Carbon Share (%)"]]
    for item in ["Cement", "Fly Ash", "GGBS", "Silica Fume", "Water", "Fine Aggregate", "Coarse Aggregate", "Chemical Admixture"]:
        c_val = result.cost_breakdown_inr.get(item, 0.0)
        e_val = result.carbon_breakdown_kgco2e.get(item, 0.0)
        c_pct = (100.0 * c_val / result.total_cost_inr_per_m3) if result.total_cost_inr_per_m3 > 0 else 0.0
        e_pct = (100.0 * e_val / result.total_carbon_kgco2e_per_m3) if result.total_carbon_kgco2e_per_m3 > 0 else 0.0
        cc_rows.append([item, f"{c_val:.2f}", f"{c_pct:.1f}%", f"{e_val:.2f}", f"{e_pct:.1f}%"])
    cc_rows.append(["TOTAL", f"{result.total_cost_inr_per_m3:.2f}", "100.0%", f"{result.total_carbon_kgco2e_per_m3:.2f}", "100.0%"])
    story.append(_styled_table(cc_rows, [45 * mm, 32 * mm, 25 * mm, 46 * mm, 30 * mm]))

    # 8. Step-by-step Calculations (Page 2)
    story.append(PageBreak())
    story.append(Paragraph("6. Step-by-Step Engineering Calculation Sheet", h2))
    calc_rows = [["#", "Step", "Formula & Substitution", "Result", "Reference"]]
    for st in result.calculation_steps:
        calc_rows.append(
            [
                str(st.step_number),
                Paragraph(f"<b>{st.title}</b>", small),
                Paragraph(f"{st.formula}<br/><i>{st.substituted}</i>", small),
                Paragraph(f"{st.result_display} {st.units}", small),
                Paragraph(st.code_reference, small),
            ]
        )
    story.append(_styled_table(calc_rows, [8 * mm, 36 * mm, 64 * mm, 34 * mm, 36 * mm]))

    # 9. Trial Mix Validation, Assumptions & References
    story.append(Paragraph("7. Trial Mix Validation Requirements (IS 10262:2019 Cl. 5.8)", h2))
    story.append(
        Paragraph(
            "Trial Mix No. 1 above must be batched in the laboratory to verify slump, cohesion, bleeding, and "
            "segregation resistance. Adjust water/admixture at constant w/cm (Trial Mix 2), then cast Trial Mixes 3 & 4 "
            "varying free w/cm by +/-10% at Trial 2 water content to establish a verified 28-day strength vs. w/cm curve.",
            body,
        )
    )

    story.append(Paragraph("8. Assumptions, Verification Flags & Code References", h2))
    all_notes = result.assumptions_applied + result.verification_flags
    if all_notes:
        for n in all_notes:
            story.append(Paragraph(f"• {n}", small))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Primary Standards: IS 10262:2019 (2nd Rev.), IS 456:2000 (4th Rev. incl. Amend 1–3), "
            "IS 383:2016 (3rd Rev. incl. Amend 1), IS 9103:1999 (1st Rev. incl. Amend 1–2), "
            "IS 3812 (Part 1):2013, IS 16714:2018.",
            small,
        )
    )

    doc.build(story)
    return buf.getvalue()
