# Assumptions and Limitations — MixDesign Pro

This document records all engineering assumptions, empirical approximations, unstated edge cases, and code limitations identified across the `/references/` standards.

---

## 1. Explicit Engineering Assumptions (Where Code Leaves Gaps)

1. **High-Strength Concrete `P_ca` Adjustment Slope (`IS 10262:2019 Cl. 6.2.7` vs `Annex D-8`):**
   - *Gap:* `Cl. 6.2.7` (PDF p. 10) states Table 10 values are for `w/cm = 0.30` but omits any numerical adjustment formula for other `w/cm` values. However, `Annex D-8` (PDF p. 29) adjusts `0.66` (at `w/cm = 0.30`) to `0.667` for `w/cm = 0.264`, which matches `0.66 + 0.2 * (0.30 - 0.264) = 0.6672`.
   - *Assumption:* Apply `0.2 * (0.30 - w/cm)` (`±0.01` per `∓0.05`) to Table 10, flagged as an inferred rule from Annex D-8 requiring user review/override option.
2. **IS 456 Table 6 Minimum Cement Adjustment for `MSA > 40 mm` or `12.5 mm`:**
   - *Gap:* `IS 456 Table 6` (PDF p. 34) only defines adjustments for `10 mm` (`+40`), `20 mm` (`0`), and `40 mm` (`-30 kg/m³`). Yet `IS 10262:2019 Annex F-7` (PDF p. 35) applies `-30 kg/m³` to `150 mm` MSA mass concrete.
   - *Assumption:* For `MSA >= 40 mm` (`40, 80, 150 mm`), apply `-30 kg/m³` consistent with Annex F-7; for `12.5 mm` (used in HSC Table 7/8/10), do NOT invent an interpolated Table 6 adjustment—use `0` or require explicit user input.
3. **Specific Gravity of Mixing Water (`G_w = 1.0`):**
   - Standard physical assumption used throughout `IS 10262:2019 Annexes A–F`.
4. **Fig. 1 Graphical Curve Reading & Default PPC/PSC Mapping:**
   - `IS 10262:2019 Fig. 1 Note 2` (PDF p. 6) permits using Curve 2 for PPC/PSC when actual 28-day cement strength is unknown.
   - Digitized Fig. 1 curve reading has an inherent graphical tolerance of `±0.01` in `w/c` relative to manual reading (evidenced by `Annex A` reading `0.36` for `48.25 MPa` where Curve 2 sits at `~48.54 MPa` at `0.35` and `~46.98 MPa` at `0.36`).
5. **Intermediate Aggregate Moisture (`0 < total_moisture < absorption`):**
   - `IS 10262:2019` worked examples explicitly show dry (`0%` moisture, `Annex A-11`) and wet (`total > absorption`, `Annex B-11`) cases, without showing partially dry (`0 < total < absorption`) aggregates. Extending via `(total_moisture - absorption)` handles partially dry states consistently, subject to user confirmation.
6. **Table 8 Interpolation for High-Strength Concrete (`IS 10262:2019 Cl. 6.2.5`):**
   - `Annex D-5` rounds `79.9 MPa` up to the `80 MPa` row (`0.29`) rather than interpolating between `75` and `80 MPa`. The engine should support step-up (conservative) or linear interpolation as a documented toggle.

---

## 2. Empirical Limitations & Non-Automatable Requirements

1. **Trial Mixes Are Mandatory (`IS 10262 Cl. 5.8, 6.2.9, 8.2, 9.11`):**
   - All calculated mix proportions are **preliminary trial proportions only** (Trial Mix No. 1). Laboratory trial batches (Trials 2, 3, and 4) and field trials are mandatory to finalize workability, cohesion, and strength.
2. **Admixture Water Reduction & Dosage (`IS 10262 Cl. 5.3, Annex G`):**
   - Admixture dosage (`%`) and water reduction (`%`) cannot be computed analytically from chemical type alone; they depend on specific commercial product performance and cement-admixture compatibility (`Annex G-5`, Marsh cone / trial batches). They must be entered by the engineer (with code typical ranges shown as guidance only).
3. **Liquid Admixture Water Contribution (`IS 10262 Cl. 5.1.1 Note, 6.2.4 Note`):**
   - When `w/c` approaches durability upper limits, water inside liquid admixtures must be accounted for, which requires the user-supplied solid/dry material content (`%`) of the admixture (`IS 9103 Table 2`).
4. **High-Strength Concrete with Non-53 MPa Cement or Non-Angular Aggregates (`Cl. 6.2.4, Table 8 Note`):**
   - `Table 8` assumes `>= 53 MPa` cement, silica fume, and HRWRA. `Table 7` assumes clean, well-shaped angular CA and specifies no shape-deduction constants for rounded/sub-angular aggregates.
5. **High-Strength Concrete with Zone IV Fine Aggregate (`Table 10`):**
   - `IS 10262 Table 10` (PDF p. 12) omits Zone IV entirely (`Zones I–III` only). Thus HSC mix proportioning with Zone IV sand cannot be tabulated from Table 10.
6. **Self-Compacting Concrete (SCC) Parameters (`Cl. 8.2, 8.3`):**
   - Initial water content (`150–210 kg/m³`), target powder (`400–600 kg/m³`), fly ash replacement (`25–50%`), superplasticizer dosage, and VMA dosage are engineering selections, not deterministic outputs, and must be iterated with fresh SCC tests (`IS 1199 Part 6`: slump flow, L-box, V-funnel, sieve segregation).
7. **Intermediate MSA Sizes (`12.5 mm`, `16 mm`) in Ordinary/Standard Concrete:**
   - `IS 10262 Tables 3, 4, and 5` only provide values for `10, 20, and 40 mm` MSA (`12.5 mm` is only tabulated in Section 3 High Strength Concrete `Tables 6, 7, 8, 10`). Do not silently extrapolate without explicit user approval.
8. **Special Cements (`IS 456 Cl. 5.1`):**
   - Rapid hardening (`IS 8041`), low heat (`IS 12600`), sulphate resisting (`IS 12330`), hydrophobic (`IS 8043`), high alumina (`IS 6452`), and supersulphated (`IS 6909`) cements have no `w/c` vs. strength curves in `IS 10262:2019 Fig. 1`.
9. **Structural Design Above M55 (`IS 456 Table 2 Note 2`):**
   - Structural design parameters in `IS 456:2000` (e.g., `E_c`, `tau_c` Tables 19–20) may not apply above `M55`.
10. **Aggregate Testing & ASR / Deleterious Limits (`IS 383:2016`):**
    - Mechanical, petrographic, chemical, and grading compliance depend on laboratory test inputs (`IS 2386 Parts 1–8`), which are external to `/references/`.
