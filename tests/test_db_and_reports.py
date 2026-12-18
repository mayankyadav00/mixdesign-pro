"""Tests for SQLite persistence, sensitivity sweeps, and PDF/Excel/CSV report generation."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook

from database.db import (
    delete_material,
    delete_mix,
    duplicate_mix,
    get_mix,
    init_db,
    input_from_saved_row,
    list_comparisons,
    list_materials,
    list_mixes,
    rename_mix,
    save_comparison,
    save_material,
    save_mix,
)
from engine import MixDesignInput, calculate_mix_design
from engine.sensitivity import run_sensitivity_sweep
from reports import generate_csv_bytes, generate_excel_bytes, generate_mix_pdf_bytes


def test_sqlite_crud_and_materials(tmp_path: Path):
    db_file = tmp_path / "test_mixdesign.db"
    init_db(db_file)

    mats = list_materials(db_path=db_file)
    assert len(mats) >= 10

    custom_id = save_material(
        {
            "category": "Fly Ash",
            "name": "Custom Siliceous FA",
            "subtype": "Class F",
            "specific_gravity": 2.25,
            "water_absorption_pct": 0.0,
            "moisture_content_pct": 0.0,
            "unit_price_inr_per_kg": 1.8,
            "carbon_factor_kgco2e_per_kg": 0.015,
            "data_provenance": "User-provided lab certificate",
            "is_user_defined": 1,
        },
        db_path=db_file,
    )
    assert custom_id
    delete_material(custom_id, db_path=db_file)

    res1 = calculate_mix_design(MixDesignInput(project_name="Bridge Deck", mix_name="Trial-1", grade="M35"))
    res2 = calculate_mix_design(
        MixDesignInput(project_name="Bridge Deck", mix_name="Trial-2", grade="M35", fly_ash_pct=25.0)
    )
    id1 = save_mix(res1, db_path=db_file)
    id2 = save_mix(res2, db_path=db_file)

    rows = list_mixes(db_path=db_file)
    assert len(rows) == 2

    fetched = get_mix(id1, db_path=db_file)
    assert fetched is not None
    rebuilt_input = input_from_saved_row(fetched)
    assert rebuilt_input.project_name == "Bridge Deck"
    assert rebuilt_input.grade == "M35"

    rename_mix(id1, "Flyover Girder", "Trial-1-RevA", db_path=db_file)
    assert get_mix(id1, db_path=db_file)["project_name"] == "Flyover Girder"

    dup_id = duplicate_mix(id2, db_path=db_file)
    assert dup_id is not None
    assert len(list_mixes(db_path=db_file)) == 3

    save_comparison("Baseline vs FA", [id1, id2], {"notes": "test"}, db_path=db_file)
    comps = list_comparisons(db_path=db_file)
    assert len(comps) == 1

    delete_mix(dup_id, db_path=db_file)
    assert len(list_mixes(db_path=db_file)) == 2


def test_sensitivity_sweep():
    base = MixDesignInput(grade="M40", exposure="Severe", fly_ash_pct=20.0)
    df = run_sensitivity_sweep(base, "fly_ash_pct", [0.0, 15.0, 30.0])
    assert len(df) == 3
    assert "cost_inr_per_m3" in df.columns
    assert "carbon_kgco2e_per_m3" in df.columns
    assert df.loc[2, "carbon_kgco2e_per_m3"] < df.loc[0, "carbon_kgco2e_per_m3"]


def test_reports_pdf_excel_csv():
    res1 = calculate_mix_design(MixDesignInput(project_name="Port Berth", mix_name="OPC-Baseline", grade="M40", exposure="Severe"))
    res2 = calculate_mix_design(
        MixDesignInput(project_name="Port Berth", mix_name="GGBS-40", grade="M40", exposure="Severe", ggbs_pct=40.0)
    )

    pdf_bytes = generate_mix_pdf_bytes(res1)
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 2500

    xlsx_bytes = generate_excel_bytes(res1, comparison_results=[res1, res2])
    wb = load_workbook(BytesIO(xlsx_bytes))
    assert wb.sheetnames == ["Inputs", "Calculations", "Results", "Cost & Carbon", "Comparisons"]
    assert wb["Comparisons"].max_row == 3

    csv_bytes = generate_csv_bytes([res1, res2])
    text = csv_bytes.decode("utf-8")
    assert "OPC-Baseline" in text
    assert "GGBS-40" in text
