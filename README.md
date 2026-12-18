# MixDesign Pro — Concrete Mix Design & Optimisation System

**MixDesign Pro** is an Indian Standard concrete mix proportioning, durability auditing, cost estimation, embodied carbon assessment, and constrained multi-objective optimisation platform built for civil engineering design workflows and research.

The calculation engine implements **IS 10262:2019** (*Concrete Mix Proportioning — Guidelines*) alongside **IS 456:2000** (*Code of Practice for Plain and Reinforced Concrete*, including Amendments 1–3), cross-checked against **IS 383:2016**, **IS 9103:1999**, **IS 3812 (Part 1):2013**, and **IS 16714:2018**.

> **Engineering Notice:** MixDesign Pro calculates **theoretical trial mix proportions** only. Calculated mixes do **not** guarantee field compressive strength and do **not** substitute for laboratory trial mixes (Trials 1–4 per IS 10262:2019 Cl. 5.8) or professional structural engineering sign-off. Default unit rates and embodied carbon factors are **illustrative Indian regional estimates** unless replaced with project-specific BOQ quotes and verified EPDs.

---

## Key Features

- **Full-Precision IS 10262:2019 Calculation Engine (`engine/`):**
  - Supports **Ordinary & Standard Concrete** (`M10–M60`), **High-Strength Concrete** (`M65–M80` / HSC Tables 8–10), **Self-Compacting Concrete (SCC)** (`Cl. 8`, Annex E / IS 456 Annex J), and **Mass Concrete** (`Cl. 9`, Annex F up to `150 mm` MSA).
  - Separates **four distinct engineering assessment pillars**:
    1. **Mathematical Validity** (physical finiteness, cross-field admixture sanity, positive remaining aggregate volume, non-negative batch water, `< 0.005 m³` absolute volume balance).
    2. **Code-Limit Checks** (IS 456 Tables 4, 5, 6; Cl. 8.2.4.2; Cl. 8.2.8; Cl. 10.3.3 evaluated at full floating-point precision on actual final constituent masses).
    3. **Material Suitability** (SCM replacement envelopes per IS 10262 Table 9 & IS 456 Annex J-3(b), PPC/PSC double-blending guard, Zone IV sand suitability in RCC, liquid admixture water accounting per Cl. 5.1.1 Note, and explicit `Verification Required` states where external standards such as `IS 1489 (Part 1)`, `IS 455`, or `IS 15388` are outside scope).
    4. **Laboratory Strength Validation** (always explicitly flagged as mandatory Trial Mixes 1–4; never claims field validation).
  - Mathematically consistent **oven-dry moisture conversion basis** (IS 2386 Part 3 continuous across Dry, Sub-SSD, SSD, and Wet stockpiles) with optional BIS Annex B-11 SSD shortcut mode for textbook benchmark verification.
  - Liquid chemical admixture water accounting via `admixture_dry_content_pct` without double-counting mass or absolute volume.
- **Constrained Multi-Objective Optimisation (`engine/optimisation.py`):**
  - Grid + SciPy SLSQP search across Fly Ash, GGBS, admixture water reduction, and cementitious adjustment bounds (`min_cost`, `min_carbon`, and weighted `balanced` modes) with Pareto frontier extraction.
  - Explicitly refuses to assume strength constancy across binder chemistry changes; all Pareto candidates remain labelled as theoretical candidates requiring laboratory trial confirmation.
- **Multi-Page Engineering Interface (`pages/`):**
  - 9 integrated Streamlit views: **Dashboard**, **New Mix Design** (5-step wizard), **Results** (KPIs, Plotly mass/volume charts, step-by-step calculation sheet), **Mix Comparison** (4+ simultaneous mixes), **Optimisation Studio**, **Sensitivity Analysis**, **Material Library**, **Project History**, and **Engineering Reference**.
  - Light & Dark engineering themes with high-contrast WCAG-checked typography.
- **Traceable Technical Exports (`reports/`):**
  - Multi-page **PDF technical report** (`ReportLab`), 5-sheet **Excel workbook** (`OpenPyXL`), and UTF-8 **CSV** export.
- **Session-Isolated Persistence (`database/`):**
  - Local SQLite storage isolates saved trial mixes, comparisons, and user-defined materials by cryptographic browser `session_id` so public Streamlit Community Cloud visitors cannot browse, rename, duplicate, or delete each other's work.

---

## Screenshots

### Results & 4-Tier Assessment (Dark Theme)
![MixDesign Pro Results Top Banner](docs/screenshots/results_dark_banner.png)
![MixDesign Pro Charts & 4-Tier Statuses](docs/screenshots/results_dark_overview.png)

### Parametric Sensitivity Analysis (Light Theme)
![MixDesign Pro Parametric Sensitivity](docs/screenshots/sensitivity_light.png)

---

## Project Architecture

```text
MixDesign-Pro/
├── app.py                        # Streamlit multipage entrypoint & theme switcher
├── engine/                       # UI-independent SI calculation core
│   ├── mix_design.py             # Main IS 10262 workflow, validation & water balance
│   ├── strength.py               # Target strength f'_ck, S, X, digitized Fig. 1 & Table 8
│   ├── water_content.py          # Table 4/7/14 water, shape, slump & admixture reductions
│   ├── aggregates.py             # CA/FA volume fractions, pumpability & mass mortar checks
│   ├── moisture.py               # IS 2386 Part 3 oven-dry & BIS Annex B moisture conversions
│   ├── durability.py             # IS 456 code-limit vs material suitability evaluator
│   ├── optimisation.py           # SciPy SLSQP + Pareto frontier generator
│   ├── sensitivity.py            # Parametric sweeps across 6 design/economic drivers
│   ├── cost.py & sustainability.py
│   └── models.py                 # Typed dataclasses & 4-tier status contracts
├── database/
│   └── db.py                     # Session-isolated SQLite persistence & catalog seeding
├── reports/
│   ├── pdf_report.py             # ReportLab multi-section PDF technical report
│   ├── excel_export.py           # OpenPyXL 5-worksheet workbook
│   └── csv_export.py             # Tabular CSV export
├── components/                   # Reusable session state, Plotly charts & CSS theme
├── pages/                        # 9 Streamlit UI pages
├── data/engineering/             # Traceable JSON tables, rules & validation cases
├── docs/engineering/             # Formulas, methodology, assumptions & reference audit
├── tests/                        # 36 pytest tests (BIS Annexes A-F, M20-M50, regressions)
├── VALIDATION_REPORT.md          # Detailed benchmark comparison & edge-case verification
├── CHANGELOG.md                  # Audit remediation & verification log
└── requirements.txt
```

---

## Installation & Local Execution

### Prerequisites
- Python **3.11+** (tested on Python `3.13.5`)
- `git` / virtual environment tooling

### Setup

```bash
git clone <repository-url>
cd MixDesign-Pro
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### Run Automated Tests

```bash
pytest -v
```

### Launch the Streamlit Application

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Verification & Sample Benchmark Results

All `36` automated tests pass (`36 passed in 3.69s`), spanning **IS 10262:2019 Annexes A–F**, manually verifiable **M20–M50** mixes, database session isolation, exports, and 11 engineering/numerical audit regressions.

| Benchmark Case | Target Mean Strength $f'_{ck}$ (MPa) | Net Water (kg/m³) | Cement (kg/m³) | SCM (kg/m³) | Fine Agg SSD (kg/m³) | Coarse Agg SSD (kg/m³) | Volume Error (m³) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Annex A** (M40 PPC, Dry) | 48.25 | 148.0 | 411.0 | 0.0 | 649.0 | 1235.0 | -0.00006 |
| **Annex B** (M40 + 30% FA, Wet) | 48.25 | 155.0 | 332.0 | 142.0 | 720.0 | 1067.0 | +0.00021 |
| **Annex C** (M40 + 40% GGBS) | 48.25 | 155.0 | 259.0 | 172.0 | 764.0 | 1105.0 | -0.00011 |
| **Annex D** (M70 HSC, FA+SF) | 79.90 | 141.0 | 428.25 | 80.0 FA + 26.75 SF | 588.0 | 1220.0 | +0.00010 |
| **Annex E** (M30 SCC, 35% FA) | 38.25 | 190.0 | 287.0 | 155.0 | 975.0 | 734.0 | -0.00001 |
| **Annex F** (M15 Mass 150 mm) | 20.77 | 115.0 | 166.0 | 55.0 | 478.0 | 1712.0 | -0.00010 |

See [VALIDATION_REPORT.md](VALIDATION_REPORT.md) for full expected-vs-actual tables, M20–M50 results, and edge-case test evidence.

---

## Deploying to Streamlit Community Cloud

1. Push the repository to GitHub (ensuring copyrighted `references/*.pdf`, local `database/*.db`, and secrets remain excluded by `.gitignore`).
2. In Streamlit Community Cloud, set:
   - **Main file path:** `app.py`
   - **Python version:** `3.11` or newer
3. Dependencies are resolved from `requirements.txt` and UI defaults from `.streamlit/config.toml`.
4. Each concurrent browser visitor automatically receives an ephemeral workspace `session_id`, preventing cross-user read, rename, duplicate, or delete operations in shared local SQLite storage.

---

## Known Limitations

- **No Laboratory Strength Prediction Model:** MixDesign Pro applies code-based target strength selection and digitized IS 10262 Fig. 1 / Table 8 curves rather than predicting compressive strength empirically across variable SCM chemistries. Laboratory Trials 1–4 remain mandatory.
- **Digitized Graphical Curves:** IS 10262:2019 Fig. 1 (`w/c` vs. 28-day strength for OPC 33/43/53) is digitized at discrete coordinates with piecewise-linear interpolation (~$\pm 0.01$ tolerance vs visual chart reading); manual experimental `w/c` override is supported for project-specific cement curves.
- **External Product Standards Absent:** Referenced product standards such as **IS 1489 (Part 1)** (PPC), **IS 455** (PSC), and **IS 15388** (Silica Fume) are not bundled; mixes exceeding supplied benchmark/table bounds trigger `Verification Required`.
- **Illustrative Economic & EPD Defaults:** Default INR prices and cradle-to-gate carbon emission factors are educational planning placeholders and must be replaced with supplier BOQ quotes and certified EPDs prior to procurement decisions.

---

## License & Copyright Notice

Software source code is released under the project [LICENSE](LICENSE). Bureau of Indian Standards (BIS) reference PDFs and copyrighted standard texts are **not** distributed in this public repository.
