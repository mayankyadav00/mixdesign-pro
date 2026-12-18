# Calculation Methodology — MixDesign Pro

This document defines the exact step-by-step calculation pipelines for all four concrete mix proportioning workflows specified in `IS 10262 : 2019` (Sections 2–5), coupled with `IS 456 : 2000` durability checks and field moisture adjustments.

---

## 1. Workflow A — Ordinary & Standard Concrete (IS 10262 : 2019 Section 2, Cl. 5)

Applicable to ordinary grades (`M10–M20`) and standard grades (`M25–M55` / `M60`). Reference benchmarks: `Annex A` (PPC), `Annex B` (OPC + Fly Ash), `Annex C` (OPC + GGBS).

1. **Collect Stipulations & Material Test Data (`Cl. 4.1`, PDF pp. 3–4):**
   - Grade (`f_ck`), cement type/grade & `G_c`, MSA (`10, 20, or 40 mm`), exposure condition (`Mild–Extreme`, plain vs. reinforced, or sulphate class), workability (`slump`), placing method (pumped vs. non-pumped), site control (`Good/Fair` or established `S` from `>= 30` samples), CA shape & `G_CA` (SSD), FA grading zone (`I–IV`) & `G_FA` (SSD), absorption & total moisture of CA/FA, SCM type/SG/dosage, chemical admixture type/SG/dosage/water-reduction %.
2. **Target Mean Compressive Strength (`Cl. 4.2`, PDF pp. 4–5):**
   - Obtain `S` (sample-based `Cl. 4.2.1.2` if `n >= 30`, else `Table 2` + `1.0` if `Fair` control) and `X` (`Table 1`).
   - Compute `f'_ck = max(f_ck + 1.65 * S, f_ck + X)`.
3. **Approximate Entrapped Air (`Cl. 5.2`, Table 3, PDF p. 5):**
   - `1.5%` (10 mm), `1.0%` (20 mm), `0.8%` (40 mm); or site data (`>= 5` results). `V_air = a_air / 100`.
4. **Select Preliminary `w/c` Ratio (`Cl. 5.1`, Fig. 1, PDF pp. 5–6):**
   - Map cement to Curve 1 (`33–43 MPa`), Curve 2 (`43–53 MPa`, or PPC/PSC without 28d data), or Curve 3 (`>= 53 MPa`).
   - Interpolate `w/c_strength` from the digitized Fig. 1 table (`strength_parameters.json`) using piecewise-linear interpolation on the `0.01 w/c` grid.
   - Check against `IS 456 Table 5` (and `Table 4` if sulphate exposure applies): `w/c_adopted = min(w/c_strength, w/c_durability_max)`.
   - *Flag if `f'_ck` lies outside Curve range `[14.62, 73.81] MPa` or `w/c < 0.25` / `w/c > 0.65`.*
5. **Select Mixing Water Content (`Cl. 5.3`, Table 4, PDF pp. 7–8):**
   - Base `W_50` from Table 4 (`208` for 10 mm, `186` for 20 mm, `165 kg/m³` for 40 mm).
   - Subtract aggregate shape reduction (`0` angular, `10` sub-angular, `15` gravel w/ some crushed, `20` rounded gravel).
   - Adjust for slump: `W_slump = W_base * (1 + 0.03 * (Slump - 50) / 25)`.
   - Apply admixture water reduction: `W_net = W_slump * (1 - R_admix / 100)`.
   - Note BIS example rounding: `Annex A, B, C` round `W_net` to nearest integer `kg/m³` (`147.52 -> 148`, `155.25 -> 155`).
6. **Calculate Cementitious & SCM Contents (`Cl. 5.4`, PDF pp. 7–8):**
   - `M_cm,0 = W_net / (w/c_adopted)`.
   - If using SCMs (especially fly ash `>= 20%`), optionally apply preliminary increase `I_cm` (e.g., `+10%` per `Cl. 5.4.1`, `Annex B-7`), then `w/cm_final = W_net / M_cm`.
   - Enforce `M_cm >= M_c,min` (`IS 456 Table 5` adjusted by `Table 6` for 10/20/40 mm MSA).
   - Split: `M_SCM = M_cm * (p_SCM / 100)`, `M_OPC = M_cm - M_SCM`.
   - Check `M_OPC <= 450 kg/m³` (`IS 456 Cl. 8.2.4.2`).
7. **Coarse & Fine Aggregate Volume Fractions (`Cl. 5.5`, Table 5, PDF pp. 7–8):**
   - Lookup `P_ca,0.50` by MSA and FA Zone (`I–IV`). Warn if `Zone IV` in reinforced concrete (`Table 5 Note 4`).
   - Adjust for actual `w/cm`: `P_ca,1 = P_ca,0.50 + 0.2 * (0.50 - w/cm_final)`.
   - If pumpable / congested steel (`Cl. 5.5.2`), apply user-selected reduction `R_pump` (`0–10%`): `P_ca = P_ca,1 * (1 - R_pump / 100)`, `P_fa = 1 - P_ca`.
8. **Absolute Volume Batch Calculations (`Cl. 5.7`, PDF p. 8):**
   - Compute `V_c`, `V_SCM`, `V_w`, `V_admix` (`M_admix = dosage_% / 100 * M_cm`).
   - `V_agg = (1 - V_air) - (V_c + V_SCM + V_w + V_admix)`.
   - `M_CA,SSD = V_agg * P_ca * G_CA * 1000`; `M_FA,SSD = V_agg * P_fa * G_FA * 1000`.
9. **Field Moisture / Absorption Adjustments (`Annex A-11`, `B-11`, PDF pp. 20, 24):**
   - Adjust `M_CA`, `M_FA`, and `W_added` from SSD to actual dry or wet aggregate state.
10. **Trial Mixes (`Cl. 5.8`, PDF p. 8):**
    - Output Trial 1 proportions plus guidance for Trial 2 (workability adjustment at constant `w/cm`) and Trials 3 & 4 (`w/cm ± 10%` at constant water).

---

## 2. Workflow B — High Strength Concrete M65 and Above (IS 10262 : 2019 Section 3, Cl. 6)

Applicable to `M65–M80+` up to target compressive strength `100 N/mm²`. Reference benchmark: `Annex D` (`M70`).
- **Differences from Workflow A:**
  1. **Aggregate Qualification (`Cl. 6.1.2, 6.1.3, 6.2.2`, PDF p. 9):** MSA generally `<= 20 mm` (`10–12.5 mm` preferred for `M80+`); CA crushing/impact `<= 22%`, combined flakiness & elongation `<= 30%`; Zone I or II FA preferred.
  2. **Target Strength (`Cl. 6.2.1`, PDF p. 9):** `X = 8.0 N/mm²`; assumed `S = 6.0 N/mm²` (`Table 2`, `+1.0` if Fair).
  3. **Entrapped Air (`Cl. 6.2.3`, Table 6, PDF p. 9):** `1.0%` (10.0 mm), `0.8%` (12.5 mm), `0.5%` (20.0 mm).
  4. **Select `w/cm` from Table 8 (`Cl. 6.2.5`, PDF p. 11):** Based on `f'_ck` (`70–100 MPa`) and MSA (`10, 12.5, 20 mm`), for silica fume + HRWRA mixes with `>= 53 MPa` cement. Check against `IS 456 Table 5`.
  5. **Select Water Content from Table 7 (`Cl. 6.2.4`, PDF p. 10):** `200` (10.0 mm), `195` (12.5 mm), `186 kg/m³` (20.0 mm). Adjust `±3%` per `±25 mm` slump; apply HRWRA/PCE reduction (`>= 30%`).
  6. **SCM Additions (`Cl. 6.2.6`, Table 9, PDF pp. 10–11):** Recommended dosages: Fly ash `15–30%`, GGBS `25–50%`, Metakaoline `5–15%`, Silica fume `5–10%`. Apply optional `+10%` cementitious increase (`Annex D-7`) and recalculate `w/cm`; verify `M_OPC <= 450 kg/m³` (`Cl. 6.2.6`).
  7. **CA Volume Fraction (`Cl. 6.2.7`, Table 10, PDF pp. 10, 12):** Lookup at `w/cm = 0.30` (Zones I–III only; Zone IV unlisted). Apply `0.2 * (0.30 - w/cm)` adjustment (`Annex D-8` convention) and optional `0–5%` pumpability reduction (`Cl. 6.2.7`).
  8. **Absolute Volume & Moisture Adjustments (`Cl. 6.2.8`):** Same as Workflow A.

---

## 3. Workflow C — Self-Compacting Concrete (IS 10262 : 2019 Section 4, Cl. 7–8)

Reference benchmark: `Annex E` (`M30`, `SF3`, `V1`, `SR1`).
1. **Target Strength, Air Content, and `w/cm` (`Cl. 8.2 a–c`, PDF p. 13):** Same as Workflow A (`Table 1–3`, `Fig. 1`, `IS 456 Table 5`).
2. **Select Initial Water & Cementitious Content (`Cl. 8.2 e, 8.3 b`, PDF pp. 13–14):**
   - Select initial water within `150–210 kg/m³` (`190 kg/m³` in `Annex E-7.1`) and HRWRA/PCE dosage (`>30%` water reduction capability) + optional VMA (`Cl. 8.3c`).
   - `M_cm = W_net / (w/cm_adopted)`; split into OPC and SCM (e.g., fly ash `25–50%`, `35%` in `Annex E-7.1`).
3. **Select Powder Content & Fine Aggregate Mass (`Cl. 8.1 Note, 8.2 g, 8.3 a, Annex E-7.3`, PDF pp. 13–14, 32):**
   - Select target powder (`< 0.125 mm`) in `400–600 kg/m³`.
   - `M_FA_fines_req = P_target - (M_OPC + M_SCM)`.
   - `M_FA,SSD = M_FA_fines_req / (p_<0.125 / 100)`, where `p_<0.125` is the `%` of fine aggregate passing `0.125 mm`.
4. **Coarse Aggregate Content by Remaining Volume (`Cl. 8.2 h, Annex E-7.4`, PDF pp. 13, 33):**
   - `V_ca = (1 - V_air) - (V_w + V_c + V_SCM + V_admix + V_fa)`.
   - `M_CA,SSD = V_ca * G_CA * 1000`.
   - Check FA mass share `M_FA / (M_FA + M_CA)` against typical `48–60%` (`Cl. 8.3a`; `Annex E` has `975 / (975+737) = 56.95%`).
5. **Water-to-Powder Volume Ratio Check (`Cl. 8.1 Note, 8.2 j, Annex E-7.5`, PDF pp. 13, 33):**
   - `V_powder = V_c + V_SCM + (M_FA_fines_req / (1000 * G_FA))`.
   - Check `0.85 <= (V_w / V_powder) <= 1.10`. If `< 0.85`, reduce FA content (or increase water/powder ratio); if `> 1.10`, increase FA content (or adjust powder) and recalculate (`Annex E-7.5 Note`).
6. **Fresh SCC Verification (`Cl. 7.2`, PDF pp. 12–13):** Slump flow (`SF1–SF3`), L-box (`>= 0.8`), V-funnel (`V1 <= 8s`, `V2 8–25s`), Sieve segregation (`SR1 15–20%`, `SR2 < 15%`).

---

## 4. Workflow D — Mass Concrete (IS 10262 : 2019 Section 5, Cl. 9)

Applicable to `40, 80, and 150 mm` MSA. Reference benchmark: `Annex F` (`M15`, `150 mm` rounded aggregate).
1. **Target Strength (`Cl. 9.2`, PDF p. 14):**
   - Compute `f'_ck = max(f_ck + 1.65*S, f_ck + X)`.
   - Compute cube-test target strength after wet sieving (`< 40 mm`): `f'_ck,cube = 1.20 * f'_ck` (80 mm) or `1.25 * f'_ck` (150 mm).
   - **Use `f'_ck` (NOT `f'_ck,cube`)** to read `w/c` from `Fig. 1` (`Cl. 9.5`).
2. **Air Content (`Cl. 9.3, 9.4`, Table 11, PDF p. 15):**
   - Non-air-entrained: `0.8%` (40 mm), `0.3%` (80 mm), `0.2%` (150 mm).
   - Air-entrained (`Cl. 9.4`): `3.5–4.5%` (80 mm), `3.0–4.0%` (150 mm).
3. **Water Content (`Cl. 9.4`, Table 12, PDF p. 15):**
   - Base `W_50`: `165` (40 mm), `145` (80 mm), `125 kg/m³` (150 mm).
   - Subtract rounded gravel reduction (`20` for 40 mm, `15` for 80 mm, `10 kg/m³` for 150 mm).
   - Subtract `8 kg/m³` if air-entrained (`Table 12 Note 1`).
   - Adjust `±3%` per `±25 mm` slump; apply plasticizer reduction (`5–10%`) if used.
4. **Cementitious Content & Durability Check (`Cl. 9.6`, PDF pp. 15–16):**
   - Same as Workflow A (`+10%` preliminary trial increase when fly ash `>= 20%` or GGBS `>= 30%`; `Annex F-7` uses `+15%`). Check against `IS 456 Table 5` + `Table 6`.
5. **Coarse Aggregate Proportion (`Cl. 9.7`, Table 13, PDF p. 16):**
   - Lookup Table 13 (`40, 80, 150 mm`, Zones I–IV at `w/c = 0.50`), apply `0.2 * (0.50 - w/cm)`.
6. **Absolute Volume & Mortar Content Check (`Cl. 9.8, 9.10`, Table 15, PDF pp. 16–17):**
   - Compute `M_CA,SSD` and `M_FA,SSD` via absolute volume.
   - Check `M_c = V_c + V_f + V_w + V_fa + V_air` against Table 15 (`0.39 ± 0.01` 150 mm crushed; `0.37 ± 0.01` 150 mm rounded; `0.44 ± 0.01` 80 mm crushed; `0.43 ± 0.01` 80 mm rounded). Adjust FA/cementitious if outside range.
7. **Coarse Aggregate Blending (`Cl. 9.9`, Table 14, PDF p. 17):** Combine fractions (`150–80, 80–40, 40–20, 20–10, 10–4.75 mm`) to match `Table 14` (80/150 mm) or `IS 383 Table 7` (40 mm).

---

## 5. Fig. 1 Digitization & Interpolation Methodology

- `IS 10262 : 2019` provides `Fig. 1` solely as a graphical figure without a closed-form equation.
- The embedded 1-bit CCITT Group 4 raster (`1959 × 1812 px`, PDF Object 92) was extracted and calibrated against all 9 horizontal (`0–80 N/mm²`) and 9 vertical (`0.25–0.65`) gridlines.
- Curve centerlines were sampled at `0.01 w/c` steps (`41` points per curve) and stored in [`data/engineering/strength_parameters.json`](../../data/engineering/strength_parameters.json).
- For any target `f'_ck` within a curve's valid strength domain, `w/c` is obtained by **piecewise-linear inverse interpolation** along that curve's strictly monotonic `(w/c, strength)` pairs. Values outside `[0.25, 0.65]` must never be extrapolated silently; the application must raise a warning requiring laboratory trials or switching to Section 3 (High Strength Concrete).
