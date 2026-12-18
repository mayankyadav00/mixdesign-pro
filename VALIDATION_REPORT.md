# MixDesign Pro — Validation & Audit Verification Report

**Test Environment:** Python `3.13.5`, pytest `9.2.0`  
**Primary Reference Codes:** IS 10262:2019, IS 456:2000 (incl. Amendments 1–3), IS 383:2016, IS 9103:1999, IS 3812 (Part 1):2013, IS 16714:2018, IS 2386 (Part 3)  
**Final Automated Suite Result:** **`36 passed in 3.69s`** (0 failed, 0 skipped)

---

## 1. Benchmark Comparison: IS 10262:2019 Worked Examples (Annexes A–F)

All six BIS worked examples were executed through `engine.calculate_mix_design()` using their verified inputs (`round_intermediate_bis_style=True`, and `aggregate_moisture_basis="bis_annex_b_ssd"` for Annex B where noted). Minor 1–6 kg differences on aggregates stem from visually rounded BIS intermediate CA volume fractions (e.g., `0.5891 -> 0.59` in Annex B, `0.5832 -> 0.58` in Annex C) and integer rounding documented in `data/engineering/validation_cases.json`.

### Table 1A — Expected vs. Actual SSD Proportions & Key Metrics (Annexes A–F)

| Case ID | Metric | BIS Expected | Software Actual | Deviation | Status |
|---|---|---:|---:|---:|---|
| **Annex A** (M40 PPC, Dry) | Target Strength $f'_{ck}$ (MPa) | 48.25 | 48.25 | 0.00 | Pass |
| | Free Water (kg/m³) | 148 | 148.0 | 0.0 | Pass |
| | Cement PPC (kg/m³) | 412 | 411.0 | -1.0 | Within $\le 1.0$ kg |
| | Fine Agg SSD (kg/m³) | 648 | 649.0 | +1.0 | Within $\le 2.0$ kg |
| | Coarse Agg SSD (kg/m³) | 1234 | 1235.0 | +1.0 | Within $\le 2.0$ kg |
| | Admixture (kg/m³) | 4.12 | 4.11 | -0.01 | Within $\le 0.05$ kg |
| | **Site Dry** FA / CA / Added Water (kg/m³) | 642 / 1228 / 160 | 643.0 / 1229.0 / 160.0 | +1 / +1 / 0 | Pass |
| **Annex B** (M40 + 30% FA, Wet) | Target Strength $f'_{ck}$ (MPa) | 48.25 | 48.25 | 0.00 | Pass |
| | OPC / Fly Ash (kg/m³) | 332 / 142 | 332.0 / 142.0 | 0 / 0 | Exact |
| | Free Water (kg/m³) | 155 | 155.0 | 0.0 | Exact |
| | Fine Agg / Coarse Agg SSD (kg/m³) | 719 / 1069 | 720.0 / 1067.0 | +1 / -2 | Within $\le 3.0$ kg |
| | **Site Wet** FA / CA / Added Water (kg/m³) | 748 / 1085 / 110 | 749.0 / 1083.0 / 110.0 | +1 / -2 / 0 | Pass |
| **Annex C** (M40 + 40% GGBS) | OPC / GGBS (kg/m³) | 259 / 172 | 259.0 / 172.0 | 0 / 0 | Exact |
| | Free Water (kg/m³) | 155 | 155.0 | 0.0 | Exact |
| | Fine Agg / Coarse Agg SSD (kg/m³) | 770 / 1099 | 764.0 / 1105.0 | -6 / +6 | Within $\le 7.0$ kg |
| **Annex D** (M70 HSC, 15% FA + 5% SF) | Target Strength $f'_{ck}$ (MPa) | 79.9 | 79.9 | 0.0 | Exact |
| | OPC / Fly Ash / Silica Fume (kg/m³) | 428 / 80.25 / 26.75 | 428.25 / 80.0 / 26.75 | +0.25 / -0.25 / 0 | Within $\le 1.0$ kg |
| | Free Water (kg/m³) | 141 | 141.0 | 0.0 | Exact |
| | Fine Agg / Coarse Agg SSD (kg/m³) | 589 / 1219 | 588.0 / 1220.0 | -1 / +1 | Within $\le 4.0$ kg |
| **Annex E** (M30 SCC, 35% FA) | OPC / Fly Ash (kg/m³) | 287 / 155 | 287.0 / 155.0 | 0 / 0 | Exact |
| | Free Water (kg/m³) | 190 | 190.0 | 0.0 | Exact |
| | Fine Agg / Coarse Agg SSD (kg/m³) | 975 / 737 | 975.0 / 734.0 | 0 / -3 | Within $\le 3.0$ kg |
| | Water / Powder Ratio (vol) | 0.99 | 0.961 | -0.029 | Within $\le 0.03$ |
| **Annex F** (M15 Mass 150 mm) | Target Strength $f'_{ck}$ (MPa) | 20.77 | 20.77 | 0.00 | Exact |
| | Cube Wet-Sieved Target (MPa) | 26.0 | 26.0 | 0.0 | Exact |
| | OPC / Fly Ash (kg/m³) | 166 / 55 | 166.0 / 55.0 | 0 / 0 | Exact |
| | Free Water (kg/m³) | 115 | 115.0 | 0.0 | Exact |
| | Fine Agg / Coarse Agg SSD (kg/m³) | 478 / 1712 | 478.0 / 1712.0 | 0 / 0 | Exact |
| | Mortar Content (m³/m³) | ~0.375 | 0.375 | 0.000 | Exact |

*Note:* Annexes A, B, C, and E report `Code Limits: Pass` and `Material Suitability: Verification Required` when executed with `manual_w_c_override` (correctly flagging manual curve entry per IS 10262 Cl. 5.1/5.8), whereas Annex D and Annex F (curve/table derived) report `Pass / Pass`. In all cases `Lab Strength Validation` explicitly remains `Verification Required` pending laboratory trials.

---

## 2. Manual Verification Matrix (M20–M50 Reinforced Concrete)

Verified with `OPC 43`, 20 mm angular aggregate, Zone II fine aggregate, 75 mm slump, `0.8%` normal superplasticizer (`20%` water reduction, `40%` dry solids content), at full internal precision:

| Grade | Exposure | $f'_{ck}$ (MPa) | Final $w/cm$ | Max Allowed $w/cm$ | OPC (kg/m³) | Fly Ash (kg/m³) | Water (kg/m³) | FA SSD (kg/m³) | CA SSD (kg/m³) | Est. Cost (INR/m³)* | Est. Carbon (kgCO₂e/m³)* | Code & Suitability Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **M20** | Mild | 26.60 | 0.5109 | 0.55 | 300.00 | 0.00 | 153.26 | 748.89 | 1251.65 | ₹4,979.5 | 274.4 | Pass / Pass |
| **M25** | Moderate | 31.60 | 0.4850 | 0.50 | 316.00 | 0.00 | 153.26 | 733.52 | 1253.32 | ₹5,092.4 | 288.3 | Pass / Pass |
| **M30** | Severe | 38.25 | 0.4260 | 0.45 | 359.77 | 0.00 | 153.26 | 696.82 | 1252.36 | ₹5,402.3 | 326.1 | Pass / Pass |
| **M40** | Very severe | 48.25 | 0.3520 | 0.45 | 435.40 | 0.00 | 153.26 | 645.79 | 1237.88 | ₹5,940.4 | 391.4 | Pass / Pass |
| **M50** | Extreme | 58.25 | 0.2890 | 0.40 | 397.73 | 132.58 (25%) | 153.26 | 578.73 | 1173.04 | ₹5,841.9 | 361.7 | Pass / Pass |

\* Cost and carbon figures reflect illustrative default rates (`materials_default.json` / dataclass defaults) and must be updated with project BOQ/EPD values before procurement use.

---

## 3. Audit Edge-Case & Regression Test Summary (`tests/test_audit_regressions.py`)

| Test Function | Engineering / Software Defect Verified | Outcome |
|---|---|---|
| `test_audit_1_negative_site_batching_water_rejected` | Excessive aggregate free surface moisture producing `water_to_add_site_kg_m3 < 0` is rejected with `is_valid=False` and `mathematical_validity_status="Invalid"`. | PASS |
| `test_audit_2_admixture_cross_field_validation` | `dosage == 0` with `water_reduction > 0`, `admixture_type == "None"` with nonzero values, and out-of-range dry content (`0%` / `>100%`) are rejected. | PASS |
| `test_audit_3_excessive_scm_and_suitability_constraints` | 60% Fly Ash, 70% GGBS, 15% Silica Fume, and `PPC + 20% Fly Ash` return `material_suitability_status="Verification Required"` and never `Pass`. | PASS |
| `test_audit_4_admixture_dry_content_water_accounting_no_double_count` | `admixture_dry_content_pct=40%` deducts `60%` admixture liquid mass from added batch water (`batching_water_ssd`), sets `Water` volume strictly to tap water added, and preserves `w/cm` and `< 0.0005 m³` volume balance. | PASS |
| `test_audit_4b_unspecified_admixture_water_near_durability_limit_blocks_pass` | M25 Moderate (`w/cm=0.485` near `0.50` limit) with `admixture_dry_content_pct=None` emits verification warning AND sets `overall_status="Verification Required"`, `is_compliant=False`; providing `40%` dry solids clears the flag to `Pass`. | PASS |
| `test_audit_5_full_precision_durability_check_catches_marginal_exceedance` | Actual full-precision `0.4504` against IS 456 `<= 0.45` Severe limit fails (`code_compliance_status="Fail"`) instead of passing via 3-decimal rounding (`0.450`). | PASS |
| `test_audit_6_numerical_and_physical_input_validation` | Negative prices, negative carbon factors, `NaN`, `inf`, invalid `sulphate_class=9`, and `absorption=75%` are rejected. | PASS |
| `test_audit_7_consistent_oven_dry_moisture_conservation` | Continuous mass/water conservation holds identically across Dry (`0%`), Sub-SSD (`1%`), SSD (`2%`), and Wet (`6%`) under `oven_dry` basis (`error < 1e-9 kg`). | PASS |
| `test_audit_8_optimisation_respects_bounds_and_suitability` | SciPy SLSQP and grid respect configured `max_total_scm_pct` (including Silica Fume) and never mark `Verification Required` mixes as `is_feasible=True`. | PASS |
| `test_audit_9_four_tier_status_breakdown_and_reports` | Engine, PDF (`%PDF`), Excel (`Results` sheet), and CSV all expose Mathematical Validity, Code-Limit Checks, Material Suitability, and Lab Strength Validation distinctly. | PASS |
| `test_audit_14_sqlite_session_isolation` | Two concurrent session IDs on one shared SQLite DB cannot list, view, rename, duplicate, or delete each other's saved mixes, comparisons, or custom materials. | PASS |

---

## 4. UI & Export Verification

- **Streamlit `AppTest` Headless Sweep:** All 9 pages (`Dashboard`, `New Mix Design`, `Results`, `Mix Comparison`, `Optimisation Studio`, `Sensitivity Analysis`, `Material Library`, `Project History`, `Engineering Reference`) rendered with **0 exceptions**; PDF (`13,288` bytes), Excel (`13,336` bytes), and CSV (`741` bytes) exports validated cleanly.
- **Live Browser QA (`http://localhost:8501`, 1440×900):** Verified both Light Theme and Dark Theme across all 9 pages, confirming interactive Pareto optimisation (`40` feasible candidates, `2` Pareto-optimal), chart legibility (including Volume donut outside labels and Dark Mode alert contrast), 4-tier status pills, session isolation banner, and illustrative price/carbon caveats.

---

## 5. Remaining Engineering Limitations

1. Theoretical proportioning does **not** verify compressive strength or fresh/hardened performance without physical laboratory Trials 1–4 (`IS 10262:2019 Cl. 5.8`).
2. `IS 1489 (Part 1)`, `IS 455`, and `IS 15388` are referenced externally by IS 456:2000 and are not supplied locally; mixes relying on high SCM levels or double-blended cements remain flagged as `Verification Required`.
3. IS 10262:2019 Fig. 1 `w/c` curves are digitized piecewise-linearly; users with cement-specific strength data should supply an experimental `w/c` curve and verify via trials.
4. No chemical compatibility, heat-of-hydration, creep/shrinkage, or structural reinforcement detailing calculations are performed.

---

## 6. Final Test Run Evidence

```text
> .venv\Scripts\pytest.exe -v
============================= 36 passed in 3.69s ==============================
```
