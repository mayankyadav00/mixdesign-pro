# Engineering Rules — MixDesign Pro

This document classifies all engineering rules extracted from the `/references/` standards into four explicit categories:
1. **Mandatory Code Requirements** (`shall` / statutory compliance limits)
2. **Code Guidelines & Recommendations** (`should` / `may` / guideline tables & procedures)
3. **Empirical Relationships** (graphical curves or experimental correlations)
4. **Engineering Assumptions** (analytical conventions not explicitly stated as closed-form rules)

---

## 1. Mandatory Code Requirements

### 1.1 Durability & Exposure Constraints (`IS 456:2000`)
- **Minimum Grade, Min Cement, Max Free w/c (`Table 5`, Cl. 6.1.2, 8.2.4.1, PDF p. 33):**
  - **Plain Concrete (20 mm MSA):** Mild (`220 kg/m³`, `w/c <= 0.60`, no min grade); Moderate (`240`, `0.60`, `M15`); Severe (`250`, `0.50`, `M20`); Very severe (`260`, `0.45`, `M20`); Extreme (`280`, `0.40`, `M25`).
  - **Reinforced Concrete (20 mm MSA):** Mild (`300 kg/m³`, `w/c <= 0.55`, `M20`); Moderate (`300`, `0.50`, `M25`); Severe (`320`, `0.45`, `M30`); Very severe (`340`, `0.45`, `M35`); Extreme (`360`, `0.40`, `M40`).
  - **MSA Adjustment (`Table 6`, Cl. 8.2.4.1, PDF p. 34):** Add `+40 kg/m³` for `10 mm`, `0` for `20 mm`, `-30 kg/m³` for `40 mm` to Table 5 minimum cement contents.
- **Sea-Water / Coastal Concrete (`Cl. 8.2.8`, PDF p. 34; `Cl. 5.4.3`, PDF p. 27):** Minimum `M20` (plain) and `M30` (reinforced); sea water prohibited for concrete with embedded steel; porous/weak aggregates (`slag, broken brick, soft limestone, soft sandstone`) prohibited.
- **Total Chloride Limits (`Table 7`, Cl. 8.2.5.2, PDF p. 34):** Max total acid-soluble chloride as `Cl`: `0.4 kg/m³` (steam-cured w/ metal or prestressed), `0.6 kg/m³` (reinforced or plain w/ embedded metal), `3.0 kg/m³` (plain w/o embedded metal).
- **Total Water-Soluble Sulphates (`Cl. 8.2.5.3`, PDF p. 33):** Max `4%` as `SO3` by mass of cement (exempt: supersulphated cement `IS 6909`).
- **Mixing & Curing Water Quality (`Cl. 5.4`, `Table 1`, PDF pp. 27–28):** `pH >= 6.0`; organics `<= 200 mg/l`; inorganics `<= 3000 mg/l`; `SO3 <= 400 mg/l`; `Cl <= 500 mg/l` (RCC) / `<= 2000 mg/l` (PCC); suspended solids `<= 2000 mg/l`.
- **Under-Water Concrete (`Cl. 14.2.2`, PDF p. 40):** `w/c <= 0.60`; min cement `350 kg/m³` for 40 mm MSA.
- **Moist Curing (`Cl. 13.5.1`, PDF p. 40):** Min `7 days` (OPC) and `10 days` (blended cements, mineral admixtures, or hot/dry weather).
- **Nominal Concrete Cover (`Table 16`, Cl. 26.4.2, PDF p. 60):** Mild `20 mm`, Moderate `30 mm`, Severe `45 mm`, Very severe `50 mm`, Extreme `75 mm` (subject to bar diameter floor, `40 mm` column floor w/ small-column `25 mm` exception, `50 mm` footing floor, and `-5 mm` conditional reductions).

### 1.2 Governing `w/c` and Cementitious Selection (`IS 10262:2019`)
- **Lower `w/c` Governs (`Cl. 5.1.1`, `5.1.2`, PDF p. 5):** Adopted `w/c` or `w/cm` shall be the lesser of strength-based `w/c` and durability-limiting `w/c` (`IS 456`).
- **Minimum Cementitious Governs (`Cl. 5.4.1`, `6.2.6`, `9.6.1`, PDF pp. 7, 10, 16):** Adopted cementitious content shall be the greater of `W / (w/cm)` and `IS 456` minimum cement content.
- **Batching by Mass & Moisture Adjustment (`IS 456 Cl. 10.2.3, 10.2.5`, PDF p. 37; `IS 10262 Annex A-10 Note`, PDF p. 20):** Mix design quantities refer to SSD aggregates; site batching must adjust aggregate mass and added water for free moisture or absorption.

### 1.3 Admixture, Aggregate, and SCM Specifications
- **Admixture Dosage Caps (`IS 456 Cl. 10.3.3`, PDF p. 38):** Retarders `<= 0.5%`, plasticisers `<= 1.0%`, superplasticisers `<= 2.0%` by weight of cementitious materials (unless higher value agreed via performance test).
- **Admixture Uniformity & Acceptance (`IS 9103:1999 Tables 1A, 1B, 2 + Amend 1 & 2`, PDF pp. 7–10, 21–22):** Must meet relative density (`±0.02`), DMC/AC (`0.95T` to `<1.05T`), pH (`>= 6`), chloride declaration, and performance ratios.
- **Aggregate Quality & Manufactured Limits (`IS 383:2016 + Amend 1`, PDF pp. 4–9, 22):**
  - Combined flakiness & elongation `<= 40%` (`<= 30%` for M65+ per `IS 10262 Cl. 6.1.2`).
  - Crushing/impact `<= 30%` (wearing), impact `<= 45%` / abrasion `<= 50%` (non-wearing), `<= 22%` crushing/impact for M65+ (`IS 383 Cl. 5.4.2 Note`, `IS 10262 Cl. 6.1.2`).
  - Manufactured aggregates **prohibited** in prestressed concrete (`IS 383 Cl. 4.2.2`); RCA in RCC limited to `20%` and `<= M25` (`Table 1`); only one type of manufactured CA and one type of manufactured FA per structure (`Table 1 Note 2`).
- **Fly Ash (`IS 3812 Part 1:2013`, PDF pp. 5–6):** Must be fly ash (no bottom/pond/mound ash), Blaine `>= 320 m²/kg`, lime reactivity `>= 4.5 N/mm²`, LOI `<= 5.0%`, chlorides `<= 0.05%`, moisture `<= 2.0%`, no grinding of coarse ash to fake fineness (`Cl. 5.1`).
- **GGBS (`IS 16714:2018`, PDF pp. 3–5):** Glass content `>= 85%`, moisture `<= 1.0%`, Blaine `>= 320 m²/kg`, 28d SAI `>= 75%`, chlorides `<= 0.1%`, LOI `<= 3.0%`, hydraulic moduli `>= 1.0` (`>= 1.5` when `MnO > 2.5%`).
- **Compliance Testing (`IS 456 Cl. 15.4, 16.1, Table 11 + Amend 3`, PDF pp. 19, 42–43):** Sample = avg of 3 cubes (`±15%` max variation); 4-sample mean `>= max(f_ck + round_0.5(0.825*S), f_ck + 3.0)`, individual `>= f_ck - 3.0`.

---

## 2. Code Guidelines & Recommendations

- **Maximum OPC Content (`IS 456 Cl. 8.2.4.2`, PDF p. 32):** OPC (excluding fly ash and GGBS) should not exceed `450 kg/m³` unless special consideration is given to drying shrinkage, thermal cracking, and ASR.
- **Sulphate Attack Protection (`IS 456 Table 4`, PDF p. 32):** Cement type, min cement, and max `w/c` recommendations across Classes 1–5; protective linings for Class 5.
- **Zone IV Fine Aggregate Restriction (`IS 10262 Table 5 Note 4`, PDF p. 8; `IS 383 Table 9 Note 4`, PDF p. 9):** Do not use Zone IV sand in reinforced concrete without suitability tests.
- **Trial Mix Protocol (`IS 10262 Cl. 5.8, 6.2.9, 9.11`, PDF pp. 8, 11, 17):** Run Trial 1 -> adjust water/admixture at constant `w/c` (Trial 2) -> vary `w/c` by `±10%` at constant water (Trials 3 & 4).
- **SCM Preliminary Increase & Dosage Ranges (`IS 10262 Cl. 5.4.1, Table 9, Cl. 9.6.1`):** `+10%` trial cementitious increase suggested when fly ash `>= 20%` (or GGBS `>= 30%` in mass concrete); HSC recommended dosages: Fly ash `15–30%`, GGBS `25–50%`, Metakaoline `5–15%`, Silica fume `5–10%`.
- **Pumpability Coarse Aggregate Reduction (`IS 10262 Cl. 5.5.2, 6.2.7`):** Up to `-10%` (Ord/Std) or `-5%` (HSC) reduction in coarse aggregate volume fraction.
- **SCC Constituent Ranges (`IS 10262 Cl. 8.3`, PDF p. 14):** Powder `< 0.125 mm` `400–600 kg/m³`; water `150–210 kg/m³`; `V_w / V_powder` `0.85–1.10`; fine aggregate `48–60%` by mass of total aggregate.
- **AAR Mitigation (`IS 456 Cl. 8.2.5.4`, PDF pp. 33–34):** Low-alkali OPC (`<= 0.6% Na2O eq`), or `>= 20%` fly ash, or `>= 50%` GGBS.

---

## 3. Empirical Relationships

- **`w/c` vs. 28-Day Concrete Compressive Strength (`IS 10262 Fig. 1`, PDF p. 6):** Empirical curves for 33–43, 43–53, and >=53 MPa cements (`w/c = 0.25–0.65`).
- **High-Strength `w/cm` Table (`IS 10262 Table 8`, PDF p. 11):** Empirical table for silica fume + HRWRA mixes (`70–100 MPa` target strength, `10/12.5/20 mm` MSA).
- **Water Content vs. MSA, Shape, and Slump (`IS 10262 Tables 4, 7, 12`, `Cl. 5.3, 6.2.4, 9.4`):** Empirical Lyse-rule baseline water contents and `±3%` per `±25 mm` slump scaling.
- **Coarse Aggregate Volume Fraction (`IS 10262 Tables 5, 10, 13`):** Empirical aggregate packing fractions by MSA and fine aggregate Zone, adjusted by `±0.01` per `∓0.05` `w/c`.
- **Modulus of Elasticity (`E_c = 5000 sqrt(f_ck)`) & Flexural Strength (`f_cr = 0.7 sqrt(f_ck)`) (`IS 456 Cl. 6.2.2, 6.2.3.1`).**

---

## 4. Engineering Assumptions (Explicitly Flagged)

1. **HSC `w/cm` Adjustment on Table 10 (`IS 10262 Cl. 6.2.7` vs `Annex D-8`):** `Cl. 6.2.7` omits the numerical slope for adjusting Table 10 when `w/cm != 0.30`, whereas `Annex D-8` implicitly applies `0.2 * (0.30 - w/cm)`. Treated as an engineering assumption matching `Cl. 5.5.1` (`0.01` per `0.05`), flagged for user confirmation.
2. **Table 6 MSA Adjustment Beyond 40 mm (`IS 456 Table 6` vs `IS 10262 Annex F-7`):** `IS 456 Table 6` ends at `40 mm` (`-30 kg/m³`), while `Annex F-7` applies `-30 kg/m³` to `150 mm` mass concrete. Intermediate `12.5 mm` or `80 mm` sizes are not in `Table 6`.
3. **Specific Gravity of Water (`G_w = 1.0`):** Standard assumption used throughout `IS 10262 Annexes A–F`.
4. **PPC/PSC Default Curve (`IS 10262 Fig. 1 Note 2`):** Assumes Curve 2 (`43–53 MPa`) when actual 28-day cement strength is unknown.
5. **Fig. 1 Digitization & Interpolation:** Piecewise linear interpolation across pixel-digitized curve coordinates (0.01 `w/c` grid) introduces `±0.01` reading tolerance relative to manual visual reading.
