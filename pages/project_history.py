"""SQLite Project & Mix History management page (reopen, rename, duplicate, delete, export)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.session import get_workspace_session_id, set_active_mix
from components.theme import render_page_header
from database.db import delete_mix, duplicate_mix, get_mix, input_from_saved_row, list_mixes, rename_mix
from engine import calculate_mix_design
from reports import generate_csv_bytes, generate_excel_bytes, generate_mix_pdf_bytes


def render() -> None:
    render_page_header(
        "Project & Mix Design History",
        "Manage locally persisted trial mixes: search, reopen, rename, duplicate, delete, and export engineering reports.",
    )

    sid = get_workspace_session_id()
    st.caption(f"Workspace isolation active (Session ID: `{sid}`). Saved mixes here are private to your browser session.")
    mixes = list_mixes(session_id=sid)
    if not mixes:
        st.info("No saved mix designs found. Create a mix in **New Mix Design** or load BIS benchmarks from the Dashboard.")
        return

    search = st.text_input("Filter by Project Name, Mix Name, or Grade", placeholder="Type to filter...")
    filtered = [
        m
        for m in mixes
        if not search.strip()
        or search.lower() in m["project_name"].lower()
        or search.lower() in m["mix_name"].lower()
        or search.lower() in m["grade"].lower()
    ]

    df = pd.DataFrame(
        [
            {
                "Project": m["project_name"],
                "Mix Name": m["mix_name"],
                "Grade": m["grade"],
                "Method": m["methodology"],
                "Exposure": m["exposure"],
                "Cost (INR/m³)": round(float(m["total_cost_inr"]), 1),
                "Carbon (kgCO₂e/m³)": round(float(m["total_carbon_kgco2e"]), 1),
                "Durability": m["compliance_status"],
                "Updated": m["updated_at"],
            }
            for m in filtered
        ]
    )
    st.dataframe(df, use_container_width=True, hide_index=True)

    if not filtered:
        return

    st.divider()
    st.subheader("Manage Selected Mix Design")
    label_map = {f"{m['mix_name']} | {m['grade']} | {m['project_name']} ({m['updated_at']})": m["id"] for m in filtered}
    sel_label = st.selectbox("Select Saved Record", list(label_map.keys()))
    sel_id = label_map[sel_label]
    row = get_mix(sel_id, session_id=sid)
    if not row:
        return

    inp = input_from_saved_row(row)
    res = calculate_mix_design(inp)

    b1, b2, b3, b4 = st.columns(4)
    with b1:
        if st.button("Reopen in Results / Editor", type="primary", use_container_width=True):
            set_active_mix(inp, res)
            st.session_state.current_page = "Results"
            st.rerun()
    with b2:
        if st.button("Duplicate Mix", use_container_width=True):
            duplicate_mix(sel_id, session_id=sid)
            st.success("Mix duplicated.")
            st.rerun()
    with b3:
        st.download_button(
            "Export PDF",
            data=generate_mix_pdf_bytes(res),
            file_name=f"{inp.mix_name.replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with b4:
        st.download_button(
            "Export Excel",
            data=generate_excel_bytes(res),
            file_name=f"{inp.mix_name.replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    c_ren, c_del = st.columns([2, 1])
    with c_ren:
        with st.form("rename_mix_form"):
            r1, r2 = st.columns(2)
            with r1:
                new_proj = st.text_input("New Project Name", value=row["project_name"])
            with r2:
                new_mix = st.text_input("New Mix Name", value=row["mix_name"])
            if st.form_submit_button("Update Project / Mix Name"):
                rename_mix(sel_id, new_proj.strip() or row["project_name"], new_mix.strip() or row["mix_name"], session_id=sid)
                st.success("Updated record names.")
                st.rerun()
    with c_del:
        st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
        if st.button("Delete Selected Mix", use_container_width=True):
            delete_mix(sel_id, session_id=sid)
            st.warning("Deleted mix from SQLite.")
            st.rerun()

    st.divider()
    all_valid = [calculate_mix_design(input_from_saved_row(m)) for m in filtered]
    st.download_button(
        "Export Filtered History to CSV",
        data=generate_csv_bytes([r for r in all_valid if r.is_valid]),
        file_name="MixDesign_Pro_History.csv",
        mime="text/csv",
    )
