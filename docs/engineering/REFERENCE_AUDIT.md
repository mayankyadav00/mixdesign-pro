# Reference Audit and Implementation Readiness Report — MixDesign Pro

**Audit Date:** 2026-12-18  
**Scope:** Full inspection of all 6 Indian Standard PDFs in `/references/`, extraction of 7 structured engineering JSON files in `/data/engineering/`, and authoring of engineering documentation in `/docs/engineering/`.

---

## 1. Executive Summary & Readiness Verdict

- **Documents Inspected:** 6 BIS Indian Standard PDFs totaling 231 pages (`IS 10262:2019`, `IS 456:2000` incl. Amend 1–3, `IS 383:2016` incl. Amend 1, `IS 9103:1999` incl. Amend 1–2, `IS 3812 Part 1:2013`, `IS 16714:2018`). No separate lecture notes or external solved example files were present in `/references/`.
- **Implementation Readiness:** **READY FOR CORE MIX PROPORTIONING ENGINE** (with documented handling of graphical Fig. 1 digitization, explicit user inputs for trial/admixture parameters, and flagged manual-review edge cases below).
- **Independent Validation Suite:** All **6 independently solved BIS examples** (`IS 10262:2019` Annexes A–F) are captured in [`data/engineering/validation_cases.json`](../../data/engineering/validation_cases.json).

---

## 2. Parameter Verification Matrix

### 2.1 Verified Parameters (Ready for Implementation)
| Parameter / Rule | Source & Edition | Clause / Table / Page | Status |
| :--- | :--- | :--- | :--- |
| Concrete grades (`M10–M80`) & characteristic strength | `IS 456:2000` + Amend 3 | `Cl. 6.1`, `Table 2`, PDF pp. 18, 29 | **Verified** |
| Target mean strength `max(f_ck + 1.65S, f_ck + X)`, `X` & assumed `S` | `IS 10262:2019` | `Cl. 4.2`, `Tables 1–2`, PDF pp. 4–5 | **Verified** |
| Sample-based `S` (single & pooled 2-group) | `IS 10262:2019` | `Cl. 4.2.1.2`, PDF p. 4 | **Verified** |
| Exposure classes, min grade, min cement, max `w/c` (`20 mm` MSA) | `IS 456:2000` | `Tables 3, 5`, PDF pp. 31, 33 | **Verified** |
| Min cement MSA adjustments (`10, 20, 40 mm`) & max OPC (`450 kg/m³`) | `IS 456:2000` | `Table 6`, `Cl. 8.2.4.2`, PDF pp. 32, 34 | **Verified** |
| Sulphate attack classes 1–5 (incl. Amend 1 "Free" fix) | `IS 456:2000` + Amend 1 | `Table 4`, PDF pp. 11, 32 | **Verified** |
| Chloride limits, sulphate limit (`4%`), water quality limits, cover | `IS 456:2000` | `Tables 1, 7, 16`, `Cl. 8.2.5.3`, PDF pp. 28, 33–34, 60 | **Verified** |
| Compliance criteria (`±15%` sample, `f_ck+3` / `f_ck-3` per Amend 3) | `IS 456:2000` + Amend 1, 3 | `Cl. 15.4, 16.1`, `Table 11`, PDF pp. 11, 19, 42–43 | **Verified** |
| Entrapped air (`Tables 3, 6, 11`) & base water (`Tables 4, 7, 12`) | `IS 10262:2019` | `Cl. 5.2, 5.3, 6.2.3–6.2.4, 9.3–9.4`, PDF pp. 5, 7, 9–10, 15 | **Verified** |
| Shape reductions (`Cl. 5.3, 9.4`) & `±3%` per `±25 mm` slump rule | `IS 10262:2019` | `Cl. 5.3, 6.2.4, 9.4`, PDF pp. 7, 10, 15 | **Verified** |
| HSC `w/cm` (`Table 8`), SCM dosage ranges (`Table 9`), `P_ca` (`Table 10`) | `IS 10262:2019` | `Cl. 6.2.5–6.2.7`, PDF pp. 10–12 | **Verified** |
| Ordinary/Std & Mass `P_ca` (`Tables 5, 13`) & `0.2*(0.50-w/cm)` rule | `IS 10262:2019` | `Cl. 5.5, 9.7`, PDF pp. 7–8, 16 | **Verified** |
| Absolute volume equations & dry/wet aggregate moisture adjustments | `IS 10262:2019` | `Cl. 5.7`, `Annex A-11, B-11`, PDF pp. 8, 20, 24 | **Verified** |
| SCC fresh classes (`SF1–3, V1–2, SR1–2, L-box`), ranges, `V_w/V_powder` | `IS 10262:2019` | `Cl. 7.2, 8.1–8.3`, PDF pp. 12–14 | **Verified** |
| Mass concrete wet-sieving factor (`1.20 / 1.25`), mortar check (`Table 15`), grading (`Table 14`) | `IS 10262:2019` | `Cl. 9.2, 9.9, 9.10`, PDF pp. 14, 17 | **Verified** |
| Aggregate gradings, manufactured aggregate limits (`Table 1` + Amend 1) | `IS 383:2016` + Amend 1 | `Cl. 4.2, 5.3–5.7, 6.1–6.4`, PDF pp. 4–9, 22 | **Verified** |
| Admixture dosage caps (`IS 456 Cl. 10.3.3`) & `IS 9103` specs + Amend 1–2 | `IS 456:2000`, `IS 9103:1999` | `Tables 1A, 1B, 2`, PDF pp. 7–10, 21–22, 38 | **Verified** |
| Fly ash (`IS 3812 Part 1:2013`) & GGBS (`IS 16714:2018`) specifications | `IS 3812-1`, `IS 16714` | `Tables 1, 2`, PDF pp. 4–6 | **Verified** |

### 2.2 Parameters Requiring Manual Review / User Configuration
1. **Fig. 1 Graphical `w/c` vs. Strength Curve (`IS 10262:2019` PDF p. 6):** Digitized at `0.01 w/c` resolution from PDF Object 92. Within `±0.01 w/c` of BIS manual readings (`0.352` computed vs `0.36` printed in Annex A–C for `48.25 MPa`; `0.426` vs `0.43` in Annex E; `0.618` vs `0.61` in Annex F). Engineers should review/override `w/c` and confirm via trial mixes.
2. **HSC `Table 10` `w/cm` Adjustment Slope (`Cl. 6.2.7` vs `Annex D-8`):** `Cl. 6.2.7` omits the slope formula; `Annex D-8` uses `0.2 * (0.30 - w/cm)`. Must be selectable/transparent in UI.
3. **HSC Pumpability Reduction in `Annex D-8`:** `Annex D-1(g)` states "Pumping", yet `D-8` applies `0%` reduction instead of `up to 5%` (`Cl. 6.2.7`).
4. **Liquid Admixture Water Content (`Cl. 5.1.1 Note, 6.2.4 Note`):** Only enforceable if user inputs admixture dry-material % (`IS 9103 Table 2`).
5. **Preliminary SCM Cementitious Increase (`Cl. 5.4.1, 9.6.1`):** `+10%` suggested for Ord/Std/Mass (`Annex F-7` uses `+15%`, `Annex C-7` uses `0%`); requires explicit user choice.
6. **Table 6 MSA Adjustment for Mass Concrete (`150 mm`, `80 mm`):** `IS 456 Table 6` ends at `40 mm`; `Annex F-7` applies `-30 kg/m³` to `150 mm` MSA.

### 2.3 Parameters That Cannot Currently Be Implemented (Gaps in `/references/`)
1. **Special Cement `w/c` Curves:** RHPC (`IS 8041`), LHPC (`IS 12600`), SRPC (`IS 12330`), Hydrophobic (`IS 8043`), HAC (`IS 6452`), SSC (`IS 6909`) — no strength-`w/c` curves exist in `/references/`.
2. **Max Pozzolana / Slag Limits in Blended Cements (`IS 456 Table 5 Note 1`):** References `IS 1489 (Part 1)` and `IS 455`, which are absent from `/references/`.
3. **Silica Fume Physical/Chemical Compliance (`IS 15388:2003`):** Absent from `/references/`.
4. **HSC with Zone IV Sand or `MSA > 20 mm`:** `IS 10262 Table 10` omits Zone IV; `Tables 6–8, 10` stop at `20 mm`.
5. **Ord/Std Concrete with `12.5 mm` or `16 mm` MSA:** `IS 10262 Tables 3–5` and `IS 456 Table 6` only cover `10, 20, 40 mm`.
6. **Rounding Rule Standard (`IS 2:1960`):** Referenced by all 6 PDFs, absent from `/references/` (standard round-half-up/even behavior differs slightly across BIS examples—see §3).

---

## 3. Cross-Document Discrepancies, Amendments, and Typographical Findings

| # | Location | Discrepancy / Issue | Resolution / Impact |
| :- | :--- | :--- | :--- |
| 1 | `IS 456:2000 Cl. 9.2.2` (PDF p. 35) vs `IS 10262:2019 Cl. 4.2` (PDF p. 4) | `IS 456` defines `f'_ck = f_ck + 1.65 S`; `IS 10262:2019` defines `max(f_ck + 1.65 S, f_ck + X)`. | Adopt `IS 10262:2019` formula (strictly more conservative/recent). |
| 2 | `IS 456:2000 Table 8` (PDF p. 36) vs `IS 10262:2019 Table 2` (PDF p. 5) | `IS 456 Table 8` ends at `M50`; `IS 10262:2019 Table 2` extends `S=5.0` to `M55–M60` and adds `S=6.0` for `M65–M80`. | Use `IS 10262:2019 Table 2`. |
| 3 | `IS 456:2000 Table 11` (PDF p. 43) vs `Amendment No. 3` (PDF p. 19) | Tenth Reprint prints `>= f_ck + 4` and `>= f_ck - 4` for `M20+`; **Amendment No. 3 (Aug 2007)** changed both to `f_ck + 3` and `f_ck - 3`. | Apply Amendment No. 3 (`+3 / -3`). |
| 4 | `IS 456:2000 Cl. 7.1` (PDF p. 30) vs `Amend 1` (p. 11) & `Amend 3` (p. 18) | `Amend 1` replaced workability table; `Amend 3` deleted `In-situ piling` from High workability. | Apply `Amend 1` + `Amend 3` combined table. |
| 5 | `IS 456:2000 Cl. 5.2.2` (PDF p. 26) vs `IS 10262:2019 Cl. 2` (PDF p. 3) | `IS 456` references `IS 12089` (granulated slag); `IS 10262:2019` references `IS 16714:2018` (ground GGBS). | Use `IS 16714:2018` for GGBS as mineral admixture. |
| 6 | `IS 456:2000` (PDF p. 20, `Amend 3`) vs `IS 10262:2019 Sec 4` (PDF pp. 12–14) | `IS 456 Annex J` states `Slump flow: 600 mm, Min` and `sand > 38%`; `IS 10262 Cl. 7.2.1 & 8.3` defines `SF1 (550–650)`, `SF2 (660–750)`, `SF3 (760–850)` and `48–60%` FA. | Use `IS 10262:2019` classes and flag `SF1 < 600 mm` against `IS 456 Annex J`. |
| 7 | `IS 10262:2019 Table 3` (PDF p. 5) vs `Table 6` (PDF p. 9) | Entrapped air for `10 mm / 20 mm` is `1.5% / 1.0%` in Ord/Std (`Table 3`), but `1.0% / 0.5%` in HSC (`Table 6`). | Apply `Table 3` for Ord/Std/SCC and `Table 6` for HSC (`M65+`). |
| 8 | `IS 10262:2019 Cl. 5.3` (PDF p. 7) vs `Annex G-3` (PDF p. 38) | Plasticizer water reduction stated as `5–10%` (`Cl. 5.3`) vs `8–12%` (`Annex G-3`); Superplasticizer `20–30%+` (`Cl. 5.3`) vs `15–30%+` (`Annex G-3`). | Informative ranges only; user inputs actual trial reduction %. |
| 9 | `IS 383:2016 Table 1` (PDF p. 4) vs `Amendment No. 1` (PDF p. 22) | `Amend 1` deleted `Bottom ash` from Coarse Aggregate `(i)(e)` and moved it to Fine Aggregate `(ii)`, and changed `Table 3(iii)` from acid-soluble to water-soluble chloride (`0.04%`). | Apply `Amend 1` corrections. |
| 10 | `IS 9103:1999 Tables 1A, 2` (PDF pp. 7, 10) vs `Amend 1 & 2` (PDF pp. 21–22) | `Amend 1` altered SP setting-time limits and deleted `Table 1A(viii)` Loss of workability; `Amend 2` replaced `Table 2` DMC/AC tolerances (`0.95T to <1.05T`) and set pH to `6, Min`. | Apply `Amend 1` and `Amend 2`. |
| 11 | **BIS Editorial Typos in `IS 10262:2019`:** | (a) `Annex C-9(j)` (PDF p. 27) prints `0.6 971` instead of `0.6 917` (math `769.86 kg` used `0.6917`); (b) `Annex E-7.4` (PDF p. 33) prints `0.268` instead of `0.269` (math `737.06 kg` used `0.269`); (c) `Annex F-10` (PDF p. 36) prints `0.375 kg/m³` instead of `0.375 m³`; (d) `Table 15` (PDF p. 17) cites `(Clause 9.9)` instead of `(Clause 9.10)`; (e) `Cl. 4.2.1.3` (PDF p. 5) references `Table 1` instead of `Table 2`; (f) `Annex D-9.1` prints `Fly ash = 80.25 kg` (missing `/m³`). | Documented in `validation_cases.json`; calculations use the true underlying values. |

---

## 4. Approval Request

All 6 supplied reference documents have been audited, 7 structured engineering JSON knowledge-base files have been created in `/data/engineering/`, and 6 engineering documentation files have been authored in `/docs/engineering/`.

**Awaiting your approval of this Reference Audit and Implementation Readiness Report before starting application/UI development.**
