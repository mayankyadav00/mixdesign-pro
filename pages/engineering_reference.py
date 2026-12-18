"""Engineering Reference, IS code scope, formulas, audit summary, and technical glossary."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from components.theme import render_page_header

DOCS_ENG_DIR = Path(__file__).resolve().parent.parent / "docs" / "engineering"

GLOSSARY_ITEMS = [
    ("Target Mean Compressive Strength (f'_ck)", "Mean 28-day compressive strength aimed at in mix proportioning to limit the proportion of test results falling below characteristic strength f_ck (max of f_ck + 1.65*S and f_ck + X)."),
    ("Free Water-Cementitious Ratio (w/cm)", "Mass ratio of net free mixing water (excluding water absorbed by aggregates) to total cementitious binder (OPC + Fly Ash + GGBS + Silica Fume)."),
    ("Saturated Surface Dry (SSD)", "Reference moisture state of aggregate where internal pores are saturated with water while surface carries zero free moisture."),
    ("Supplementary Cementitious Materials (SCMs)", "Pozzolanic or latent hydraulic mineral admixtures such as Fly Ash (IS 3812 Part 1), GGBS (IS 16714), or Silica Fume (IS 15388)."),
    ("Entrapped Air Content", "Unintentional air voids remaining in compacted concrete as a function of Nominal Maximum Aggregate Size (IS 10262 Tables 3, 6, 11)."),
    ("Pareto Frontier", "Set of feasible concrete trial mixes for which neither cost nor embodied carbon can be reduced without worsening the other objective."),
]


def _read_doc(filename: str) -> str:
    path = DOCS_ENG_DIR / filename
    if not path.exists():
        return f"Documentation file `{filename}` not found."
    return path.read_text(encoding="utf-8")


def render() -> None:
    render_page_header(
        "Engineering Reference & Methodology",
        "Traceable documentation of IS 10262:2019 & IS 456:2000 equations, assumptions, scope, validation rules, and terminology.",
    )

    tabs = st.tabs(
        [
            "Calculation Methodology",
            "Governing Formulas",
            "Code References",
            "Assumptions & Limitations",
            "Reference Audit",
            "Technical Glossary",
        ]
    )

    with tabs[0]:
        st.markdown(_read_doc("CALCULATION_METHODOLOGY.md"))
    with tabs[1]:
        st.markdown(_read_doc("FORMULAS.md"))
    with tabs[2]:
        st.markdown(_read_doc("CODE_REFERENCES.md"))
    with tabs[3]:
        st.markdown(_read_doc("ASSUMPTIONS_AND_LIMITATIONS.md"))
    with tabs[4]:
        st.markdown(_read_doc("REFERENCE_AUDIT.md"))
    with tabs[5]:
        st.subheader("Civil Engineering & Mix Design Glossary")
        for term, defn in GLOSSARY_ITEMS:
            st.markdown(f"**{term}** — {defn}")
        st.caption(
            "Copyright Notice: MixDesign Pro references clauses and tables from published BIS Indian Standards for educational and engineering traceability without reproducing full copyrighted text."
        )
