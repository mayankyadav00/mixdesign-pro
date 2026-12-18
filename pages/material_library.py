"""SQLite Material Library CRUD page with data provenance tracking."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.session import get_workspace_session_id
from components.theme import render_page_header
from database.db import delete_material, list_materials, save_material


def render() -> None:
    render_page_header(
        "Material Library",
        "Manage Cement, Aggregate, SCM, and Admixture properties with clear data provenance (User-provided vs. Sourced vs. Illustrative).",
    )

    cats = ["All", "Cement", "Fine Aggregate", "Coarse Aggregate", "Fly Ash", "GGBS", "Silica Fume", "Admixture"]
    sel_cat = st.selectbox("Filter by Material Category", cats)
    sid = get_workspace_session_id()
    mats = list_materials(category=None if sel_cat == "All" else sel_cat, session_id=sid)

    if mats:
        df = pd.DataFrame(
            [
                {
                    "ID": m["id"],
                    "Category": m["category"],
                    "Name": m["name"],
                    "Subtype": m["subtype"],
                    "SG": m["specific_gravity"],
                    "Absorption (%)": m["water_absorption_pct"],
                    "Moisture (%)": m["moisture_content_pct"],
                    "Price (INR/kg)": m["unit_price_inr_per_kg"],
                    "Carbon (kgCO₂e/kg)": m["carbon_factor_kgco2e_per_kg"],
                    "Provenance": m["data_provenance"],
                    "Origin": "User-defined" if m["is_user_defined"] else "Default Catalog",
                }
                for m in mats
            ]
        )
        st.dataframe(df.drop(columns=["ID"]), use_container_width=True, hide_index=True)

        user_mats = [m for m in mats if m["is_user_defined"]]
        if user_mats:
            with st.expander("Delete a User-Defined Material"):
                del_map = {f"{m['name']} ({m['category']})": m["id"] for m in user_mats}
                del_lbl = st.selectbox("Select User Material", list(del_map.keys()))
                if st.button("Delete Material", type="secondary"):
                    delete_material(del_map[del_lbl], session_id=sid)
                    st.success("Material deleted.")
                    st.rerun()
    else:
        st.info("No materials found in this category.")

    st.divider()
    st.subheader("Add or Save New Material Record")
    with st.form("add_material_form"):
        f1, f2, f3 = st.columns(3)
        with f1:
            cat = st.selectbox("Category", cats[1:])
            name = st.text_input("Material Name / Supplier Grade", placeholder="e.g., UltraTech OPC 53 Batch #12")
            subtype = st.text_input("Subtype / IS Classification", placeholder="e.g., IS 269 / Class F / Zone II")
        with f2:
            sg = st.number_input("Specific Gravity", 0.50, 4.00, 2.65, 0.01)
            abs_pct = st.number_input("Water Absorption (%)", 0.0, 15.0, 0.5, 0.1)
            moist_pct = st.number_input("Moisture Content (%)", 0.0, 20.0, 0.0, 0.1)
        with f3:
            price = st.number_input("Unit Price (INR/kg)", 0.0, 1000.0, 2.0, 0.1)
            carbon = st.number_input("Carbon Factor (kgCO₂e/kg)", 0.0, 10.0, 0.05, 0.005, format="%.4f")
            prov = st.selectbox("Data Provenance", ["User-provided (Lab Test / BOQ)", "Sourced (Published EPD / Code)", "Illustrative estimate"])

        if st.form_submit_button("Save to Material Library", type="primary"):
            if not name.strip():
                st.error("Please enter a material name.")
            else:
                save_material(
                    {
                        "category": cat,
                        "name": name.strip(),
                        "subtype": subtype.strip() or "Custom",
                        "specific_gravity": sg,
                        "water_absorption_pct": abs_pct,
                        "moisture_content_pct": moist_pct,
                        "unit_price_inr_per_kg": price,
                        "carbon_factor_kgco2e_per_kg": carbon,
                        "data_provenance": prov,
                        "is_user_defined": 1,
                    },
                    session_id=sid,
                )
                st.success(f"Saved `{name}` to SQLite Material Library.")
                st.rerun()
