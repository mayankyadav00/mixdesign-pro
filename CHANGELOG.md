# Changelog — MixDesign Pro Engineering, Numerical & Reliability Audit

All changes recorded below were verified against the supplied Bureau of Indian Standards PDFs (`references/`), 36 automated `pytest` tests, Streamlit `AppTest`, and live browser inspection at `http://localhost:8501`.

---

## [Audit Remediation & Portfolio Finalisation]

### Added
- **Four-Tier Engineering Assessment Breakdown (`engine/models.py`, `engine/durability.py`, `pages/results.py`, `reports/`):**
  - Separated outputs into `mathematical_validity_status`, `code_compliance_status`, `material_suitability_status`, and `lab_validation_status` (`is_experimentally_validated=False`) across the engine, UI Results/Comparison/Optimisation views, and PDF/Excel/CSV exports.
- **Liquid Admixture Water Accounting (`engine/mix_design.py`, `engine/models.py`, `pages/new_mix.py`):**
  - Implemented `admixture_dry_content_pct` water accounting per **IS 10262:2019 Cl. 5.1.1 Note & Cl. 6.2.4 Note (PDF pp. 5, 10)**. Water inside liquid admixtures (`admixture_water_kg_m3`) is deducted from added SSD batching water (`batching_water_ssd_kg_m3`) without double-counting water volume or distorting paste `w/cm`.
- **Material Suitability Evaluator (`engine/durability.py`):**
  - Added explicit checks for Fly Ash, GGBS, Silica Fume, combined SCM replacement (`IS 10262:2019 Table 9`, `IS 456:2000 Amend 2 Cl. 5.2.1.2`, `IS 456:2000 Amend 3 Annex J-3(b)`, `IS 16714:2018 Table 2`), and factory blended cement (`PPC`/`PSC`) + site SCM double-blending. Out-of-range mixes and unverified external specifications (`IS 1489-1`, `IS 455`, `IS 15388`) return `Verification Required`.
- **Session-Isolated SQLite Persistence (`database/db.py`, `components/session.py`, `pages/*.py`):**
  - Added schema migration and query scoping via `session_id` across `mixes`, `comparisons`, and user-defined `materials`, with cryptographic per-browser session workspace IDs for safe Streamlit Community Cloud multi-user demos.
- **Comprehensive Regression Test Suite (`tests/test_audit_regressions.py`):**
  - Added 11 targeted regression tests covering Audit Items 1–9 and 14 (`36` total tests passing).
- **Project Documentation (`README.md`, `VALIDATION_REPORT.md`, `CHANGELOG.md`):**
  - Documented installation, methodology, benchmark validation results, limitations, Streamlit Community Cloud deployment, and verified screenshots (`docs/screenshots/`).

### Changed
- **Eliminated Unspecified Admixture Water Consistency Gap (`engine/durability.py`, `engine/mix_design.py`):**
  - Removed the `admixture_dosage_pct > 1.5` exemption so **any** nonzero admixture dosage with unspecified `admixture_dry_content_pct` within `0.02` of the durability `w/cm` ceiling both emits a verification warning and sets `material_suitability_status="Verification Required"` / `overall_status="Verification Required"` (never leaving `Pass` alongside a verification warning).
- **Full-Precision Internal Calculations & Strict Compliance Checks (`engine/mix_design.py`, `engine/durability.py`):**
  - Set `round_intermediate_bis_style=False` as default (keeping `True` strictly for BIS Annex reproduction), evaluated compliance directly against unrounded final batched constituent ratios, and tightened durability comparisons (`<= max_wc_limit + 1e-12`).
- **Mathematically Consistent Aggregate Moisture Basis (`engine/moisture.py`, `pages/new_mix.py`):**
  - Standardized default moisture adjustment on the **oven-dry mass basis** per `IS 2386 (Part 3)` continuously across Dry, Sub-SSD, SSD, and Wet states, while preserving optional `"bis_annex_b_ssd"` mode for BIS Annex B-11 worked-example reproduction.
- **Constrained Optimisation Hardening (`engine/optimisation.py`):**
  - Enforced all configured bounds and `max_total_scm_pct` (including `silica_fume_pct`) identically across grid exploration and SciPy SLSQP, and ensured `is_feasible` strictly requires both `code_compliance_status == "Pass"` and `material_suitability_status == "Pass"`.
- **Illustrative Rate & Carbon Labelling (`pages/results.py`, `pages/optimisation.py`, `reports/pdf_report.py`, `reports/excel_export.py`):**
  - Added explicit UI captions and report notes clarifying that pre-filled INR prices and cradle-to-gate carbon factors are illustrative regional estimates unless replaced with project BOQ/EPD data.
- **Repository Hygiene (`.gitignore`):**
  - Added exclusions for copyrighted `references/*.pdf`, local SQLite files, `.env`/secrets, generated reports, and caches.

### Fixed
- **Negative Batching Water Guard (`engine/mix_design.py`):** Mixes whose free aggregate surface moisture or liquid admixture water exceeds required mixing water (`water_to_add_site_kg_m3 < 0` or `batching_water_ssd_kg_m3 < 0`) are now rejected with `is_valid=False` and a clear engineering explanation.
- **Input & Cross-Field Validation (`engine/mix_design.py`):** Rejects `NaN`/`inf`, negative unit prices, negative carbon factors, invalid `sulphate_class`, physically invalid absorption/moisture percentages, `admixture_dosage_pct == 0` with nonzero water reduction, and `admixture_type == "None"` with nonzero admixture parameters.
- **Light/Dark Theme UI Contrast (`components/theme.py`, `components/charts.py`):** Fixed Volume donut outside percentage labels (`5.39%`, `1%`, `0.414%`) rendering white-on-white in Light Mode and fixed `[data-testid="stAlert"]` (`st.info`/`st.warning`) contrast in Dark Mode.

### Verified Code References (from supplied PDFs in `/references/`)
- `IS 10262:2019`: Cl. 5.1.1 Note (PDF p. 5), Cl. 5.8 (PDF p. 8), Cl. 6.1 Table 8–9 (PDF p. 11), Cl. 6.2.4 Note (PDF p. 10), Cl. 8.1–8.3 & Annex E (PDF pp. 13–14, 32–33), Annex A–F (PDF pp. 18–35).
- `IS 456:2000` (incl. Amend 1–3): Amend 2 Cl. 5.2.1 (PDF p. 16), Amend 3 Annex J-3(b) (PDF p. 20), Cl. 8.2.4.2 & Table 4 (PDF p. 32), Table 5 (PDF p. 33), Table 6 & Cl. 8.2.8 (PDF p. 34), Cl. 10.3.3 (PDF p. 38), Cl. 13.5.1 (PDF p. 40).
- `IS 383:2016` (+ Amend 1): Table 1 & Table 3 (PDF pp. 4, 7, 22), Table 9 Note 4 Zone IV RCC restriction (PDF p. 9).
- `IS 9103:1999` (+ Amend 1–2): Table 1A (PDF p. 7), Cl. 7.2.5 water content (PDF p. 9), Cl. 10.2 & Table 2 dry material content uniformity (PDF pp. 10, 22).
- `IS 3812 (Part 1):2013`: Chemical & physical fly ash requirements (Table 1 & 2, PDF p. 6).
- `IS 16714:2018`: Chemical & physical GGBS requirements including 50% SAI blend (Table 1 & 2, PDF pp. 4–5).
