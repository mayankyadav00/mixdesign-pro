# Engineering Formulas — MixDesign Pro

All equations below are extracted from the reference Indian Standards in `/references/`. Each formula includes variable definitions, units, applicability conditions, limitations, and exact provenance (`Document | Edition | Clause/Table/Figure | PDF Page`).

---

## 1. Target Mean Compressive Strength and Standard Deviation

### 1.1 Target Mean Compressive Strength (`f'_ck`)
- **Source:** `IS 10262 : 2019 | Cl. 4.2, 6.2.1 | Table 1 | PDF pp. 4–5`
- **Classification:** Code Guideline (`IS 10262:2019` refines `IS 456:2000 Cl. 9.2.2`, which only uses `f_ck + 1.65 S`).
$$f'_{ck} = \max\left(f_{ck} + 1.65\,S,\; f_{ck} + X\right)$$
- **Variables:**
  - `f'_ck` : Target mean compressive strength at 28 days (`N/mm²`)
  - `f_ck` : Characteristic compressive strength at 28 days (`N/mm²`, 150 mm cube)
  - `S` : Standard deviation of compressive strength (`N/mm²`)
  - `X` : Grade-based minimum margin (`N/mm²`): `5.0` (M10–M15), `5.5` (M20–M25), `6.5` (M30–M60), `8.0` (M65+)
- **Applicability & Limitations:** Applies to 28-day characteristic strength design (5% allowable defectives). For mass concrete with MSA > 40 mm, see §1.4.

### 1.2 Sample Standard Deviation — Single Group (`S`)
- **Source:** `IS 10262 : 2019 | Cl. 4.2.1.1, 4.2.1.2.1 | PDF p. 4`
- **Classification:** Mandatory Code Requirement (when plant/site records exist; also `IS 456:2000 Cl. 9.2.4.1`, PDF p. 35).
$$S = \sqrt{\frac{\sum_{i=1}^{n} (X_i - \bar{X})^2}{n - 1}}$$
- **Variables:**
  - `X_i` : Individual sample test result (average of 3 cubes per `IS 456:2000 Cl. 15.4`, PDF p. 42) (`N/mm²`)
  - `\bar{X}` : Arithmetic mean of `n` consecutive test results (`N/mm²`)
  - `n` : Number of consecutive test results (`n >= 30`, `dimensionless`)
- **Limitations:** Must be calculated separately per grade and recomputed upon significant material/equipment/mix changes (`Cl. 4.2.1.1b`).

### 1.3 Sample Standard Deviation — Two Combined Groups (`S`)
- **Source:** `IS 10262 : 2019 | Cl. 4.2.1.2.2 | PDF p. 4`
- **Classification:** Mandatory Code Requirement (when pooling two mixes of the same grade).
$$S = \sqrt{\frac{(n_1 - 1)s_1^2 + (n_2 - 1)s_2^2}{n_1 + n_2 - 2}}$$
- **Variables:**
  - `s_1, s_2` : Standard deviations of Group 1 and Group 2 (`N/mm²`)
  - `n_1, n_2` : Sample counts in Group 1 and Group 2 (`dimensionless`)
- **Applicability Conditions:** `n_1 >= 10`, `n_2 >= 10`, and `n_1 + n_2 >= 30`.

### 1.4 Mass Concrete Wet-Sieving Target Strength Adjustment
- **Source:** `IS 10262 : 2019 | Cl. 9.2, 9.5 | PDF pp. 14–15`
- **Classification:** Code Guideline
$$f'_{ck,\text{cube}} = k_{ws} \cdot f'_{ck}$$
- **Variables:**
  - `k_ws` : Wet-sieving multiplier (`1.20` for `80 mm` MSA; `1.25` for `150 mm` MSA, `dimensionless`)
- **Critical Limitation:** Accounts for strength gain when wet-sieving concrete through a 40 mm sieve to cast 150 mm cubes. **MUST NOT** be used to select `w/c` (`Cl. 9.2`, `Cl. 9.5`, `Annex F-3`).

---

## 2. Water-Cement Ratio, Water Content, and Cementitious Content

### 2.1 Water-Cement / Water-Cementitious Materials Ratio (`w/c`, `w/cm`)
- **Source:** `IS 10262 : 2019 | Cl. 3.1, 3.2, 5.1.1, 5.1.2 | PDF pp. 3, 5`
- **Classification:** Mandatory Code Requirement (definition and durability cap)
$$\frac{w}{c} = \frac{M_w}{M_c}, \qquad \frac{w}{cm} = \frac{M_w}{M_c + M_{scm}}$$
$$\left(\frac{w}{cm}\right)_{\text{adopted}} = \min\!\left(\left(\frac{w}{cm}\right)_{\text{strength}},\; \left(\frac{w}{cm}\right)_{\text{durability, IS 456}}\right)$$
- **Variables:**
  - `M_w` : Free mixing water mass corresponding to SSD aggregates (`kg/m³`)
  - `M_c` : Mass of cement (`kg/m³`)
  - `M_scm` : Combined mass of mineral admixtures (fly ash, GGBS, silica fume, metakaoline, etc.) (`kg/m³`)
- **Limitations:** When near upper durability limits, water contributed by liquid chemical admixtures shall be included (`IS 10262:2019 Cl. 5.1.1 Note, 6.2.4 Note`).

### 2.2 Slump and Admixture Adjustment to Mixing Water (`W_net`)
- **Source:** `IS 10262 : 2019 | Cl. 5.3, 6.2.4, 9.4 | Tables 4, 7, 12 | PDF pp. 7, 10, 15`
- **Classification:** Code Guideline
$$W_{\text{base,shape}} = W_{50} - \Delta W_{\text{shape}}$$
$$W_{\text{slump}} = W_{\text{base,shape}} \left[ 1 + 0.03 \left( \frac{\text{Slump} - 50}{25} \right) \right]$$
$$W_{\text{net}} = W_{\text{slump}} \left( 1 - \frac{R_{\text{admix}}}{100} \right)$$
- **Variables:**
  - `W_50` : Base water content at 50 mm slump for angular SSD coarse aggregate (`kg/m³`, Tables 4, 7, or 12)
  - `\Delta W_shape` : Aggregate shape reduction (`kg/m³`: `0` angular, `10` sub-angular, `15` gravel w/ some crushed, `20` rounded gravel for Ord/Std; for mass concrete rounded gravel: `20` for 40 mm, `15` for 80 mm, `10` for 150 mm; `-8 kg/m³` additional in mass concrete if air-entrained per Table 12 Note 1)
  - `Slump` : Target slump at placing/batching (`mm`)
  - `R_admix` : Water reduction achieved by chemical admixture at chosen dosage (`%`, e.g., `5–10%` plasticizer, `20–30%+` superplasticizer)
- **Limitations:** Linear `3%` per `25 mm` slump rule is preliminary only; final water and admixture dosage must be confirmed by trial mixes (`Cl. 5.8`).

### 2.3 Cementitious Materials Content (`M_cm`)
- **Source:** `IS 10262 : 2019 | Cl. 5.4.1, 6.2.6, 9.6.1 | PDF pp. 7, 10, 15–16`
- **Classification:** Code Guideline with Mandatory Durability Bounds (`IS 456:2000 Tables 4, 5, 6, Cl. 8.2.4.2`)
$$M_{cm,0} = \frac{W_{\text{net}}}{(w/c)_{\text{adopted}}}$$
$$M_{cm} = \max\!\left(M_{cm,0} \left(1 + \frac{I_{cm}}{100}\right),\; M_{c,\min,\text{durability}}\right)$$
$$\left(\frac{w}{cm}\right)_{\text{revised}} = \frac{W_{\text{net}}}{M_{cm}}$$
$$M_{\text{SCM},k} = M_{cm} \cdot \frac{p_k}{100}, \qquad M_{\text{OPC}} = M_{cm} - \sum_k M_{\text{SCM},k}$$
- **Variables:**
  - `I_cm` : Optional preliminary trial increase in cementitious content when using SCMs (`%`, e.g., `+10%` per `Cl. 5.4.1`, `9.6.1`, `Annex B-7`, `D-7`, or `+15%` in `Annex F-7`)
  - `M_c,min,durability` : Minimum cementitious content from `IS 456:2000 Table 5` (adjusted by `Table 6` for MSA) or `Table 4` (`kg/m³`)
  - `p_k` : Mass percentage of `k`-th SCM in total cementitious material (`%`)
- **Limitations:** Check `M_OPC <= 450 kg/m³` (`IS 456:2000 Cl. 8.2.4.2`, PDF p. 32) unless special cracking/ASR precautions are taken.

---

## 3. Aggregate Proportioning and Absolute Volume Method

### 3.1 Adjusted Coarse Aggregate Volume Fraction (`V_ca_ratio`)
- **Source:** `IS 10262 : 2019 | Cl. 5.5.1, 5.5.2, 6.2.7, 9.7 | Tables 5, 10, 13 | PDF pp. 7–8, 10, 12, 16`
- **Classification:** Code Guideline (with implicit extension in `Annex D-8` for HSC)
$$P_{ca,1} = P_{ca,\text{ref}} + 0.2 \left( (w/cm)_{\text{ref}} - (w/cm)_{\text{revised}} \right)$$
$$P_{ca} = P_{ca,1} \left( 1 - \frac{R_{\text{pump}}}{100} \right), \qquad P_{fa} = 1 - P_{ca}$$
- **Variables:**
  - `P_ca,ref` : Reference volume of coarse aggregate per unit volume of total aggregate (`dimensionless`, Table 5 or 13 at `(w/cm)_ref = 0.50`; Table 10 at `(w/cm)_ref = 0.30`)
  - `R_pump` : Optional pumpability/congested-steel reduction (`0–10%` for Ord/Std `Cl. 5.5.2`; `0–5%` for HSC `Cl. 6.2.7`)
  - `P_fa` : Volume fraction of fine aggregate in total aggregate (`dimensionless`)

### 3.2 Absolute Volume Batching Equations (`1 m³` Concrete)
- **Source:** `IS 10262 : 2019 | Cl. 5.7, 6.2.8, 9.8 | PDF pp. 8, 11, 16`
- **Classification:** Code Guideline (Physical conservation of volume)
$$V_{\text{air}} = \frac{a_{\text{air}}}{100}, \quad V_c = \frac{M_{\text{OPC}}}{1000\,G_c}, \quad V_{\text{SCM},k} = \frac{M_{\text{SCM},k}}{1000\,G_{\text{SCM},k}}$$
$$V_w = \frac{W_{\text{net}}}{1000\,G_w}, \quad V_{\text{admix}} = \frac{M_{\text{admix}}}{1000\,G_{\text{admix}}}$$
$$V_{\text{agg}} = (1 - V_{\text{air}}) - \left(V_c + \sum_k V_{\text{SCM},k} + V_w + V_{\text{admix}}\right)$$
$$M_{\text{CA,SSD}} = V_{\text{agg}} \cdot P_{ca} \cdot G_{\text{CA}} \cdot 1000, \qquad M_{\text{FA,SSD}} = V_{\text{agg}} \cdot P_{fa} \cdot G_{\text{FA}} \cdot 1000$$
- **Variables:**
  - `a_air` : Entrapped or entrained air percentage (`%`, Tables 3, 6, 11)
  - `G_c, G_SCM,k, G_w, G_admix, G_CA, G_FA` : Specific gravities (`G_w = 1.0`; aggregate specific gravities at SSD) (`dimensionless`)
  - `M_admix` : `(dosage_% / 100) * M_cm` (`kg/m³`)

---

## 4. Field Moisture & Absorption Adjustments

- **Source:** `IS 10262 : 2019 | Annex A-11, B-11 | PDF pp. 20, 24`; `IS 456 : 2000 | Cl. 10.2.5 | PDF p. 37`
- **Classification:** Mandatory Code Requirement (proportions must account for aggregate moisture state relative to SSD).

### 4.1 Dry Aggregates (`total_moisture = 0`)
$$M_{\text{agg,dry}} = \frac{M_{\text{agg,SSD}}}{1 + A_{\text{abs}}/100}$$
$$W_{\text{added}} = W_{\text{net}} + \left(M_{\text{CA,SSD}} - M_{\text{CA,dry}}\right) + \left(M_{\text{FA,SSD}} - M_{\text{FA,dry}}\right)$$

### 4.2 Wet Aggregates (`total_moisture > absorption`)
$$f_m = m_{\text{total}} - A_{\text{abs}}$$
$$M_{\text{agg,wet}} = M_{\text{agg,SSD}}\left(1 + \frac{f_m}{100}\right)$$
$$W_{\text{added}} = W_{\text{net}} - \left(M_{\text{CA,wet}} - M_{\text{CA,SSD}}\right) - \left(M_{\text{FA,wet}} - M_{\text{FA,SSD}}\right)$$
- **Variables:**
  - `A_abs` : Water absorption per `IS 2386 (Part 3)` (`%`)
  - `m_total` : Total moisture content (`%`)
  - `f_m` : Free surface moisture (`%`)
- **Note on Intermediate Moisture (`0 < m_total < A_abs`):** Generalizing both cases: `M_site = M_SSD * (1 + m_total/100) / (1 + A_abs/100)` or net absorption deficit `(A_abs - m_total)` applied to dry-basis mass. IS 10262 examples explicitly illustrate only dry (`m_total = 0`) and wet (`m_total > A_abs`) states.

---

## 5. Self-Compacting Concrete (SCC) & Mass Concrete Checks

### 5.1 SCC Fine Aggregate and Water-to-Powder Ratio
- **Source:** `IS 10262 : 2019 | Cl. 8.1 Note, Annex E-7.3, E-7.4, E-7.5 | PDF pp. 13, 32–33`
- **Classification:** Code Guideline
$$M_{\text{FA,fines\_req}} = P_{\text{target}} - (M_{\text{OPC}} + M_{\text{FA\_ash}}), \qquad M_{\text{FA,SSD}} = \frac{M_{\text{FA,fines\_req}}}{p_{<0.125}/100}$$
$$V_{\text{powder}} = \frac{M_{\text{OPC}}}{1000\,G_c} + \frac{M_{\text{SCM}}}{1000\,G_{\text{SCM}}} + \frac{M_{\text{FA,fines\_req}}}{1000\,G_{\text{FA}}}$$
$$\frac{V_w}{V_{\text{powder}}} \in [0.85,\; 1.10]$$
- **Variables:**
  - `P_target` : Selected total powder (< 0.125 mm) (`400–600 kg/m³`)
  - `p_<0.125` : Percentage of fine aggregate passing `0.125 mm` sieve (`%`)

### 5.2 Mass Concrete Mortar Content Check
- **Source:** `IS 10262 : 2019 | Cl. 9.10, Table 15, Annex F-10 | PDF pp. 16–17, 36`
- **Classification:** Code Guideline
$$M_c = V_c + V_f + V_w + V_{fa} + V_a$$
- **Requirement:** `M_c` must fall within Table 15 bounds (`0.39 ± 0.01` for 150 mm crushed; `0.37 ± 0.01` for 150 mm rounded; `0.44 ± 0.01` for 80 mm crushed; `0.43 ± 0.01` for 80 mm rounded; units `m³/m³`).

---

## 6. Derived Concrete Properties and Acceptance Equations (IS 456:2000)

- **Flexural Strength Estimate** (`IS 456:2000 Cl. 6.2.2`, PDF p. 29): `f_cr = 0.7 * sqrt(f_ck)` (`N/mm²`)
- **Modulus of Elasticity Estimate** (`IS 456:2000 Cl. 6.2.3.1`, PDF p. 29): `E_c = 5000 * sqrt(f_ck)` (`N/mm²`, `±20%`)
- **4-Sample Mean Strength Compliance** (`IS 456:2000 Table 11 + Amend 3`, PDF pp. 19, 43):
  `Mean_4 >= max(f_ck + round_0.5(0.825 * S), f_ck + 3.0)` (`N/mm²`); `Individual >= f_ck - 3.0` (`N/mm²`).

---

## 7. Material Qualification Equations (IS 3812, IS 16714, IS 9103)

- **GGBS Hydraulic Moduli** (`IS 16714:2018 Table 1`, PDF p. 4):
  1. `(CaO + MgO + (1/3) Al2O3) / (SiO2 + (2/3) Al2O3) >= 1.0`
  2. `(CaO + MgO + Al2O3) / SiO2 >= 1.0`
  3. `(CaO + CaS + 0.5 MgO + Al2O3) / (SiO2 + MnO) >= 1.5` (when `MnO > 2.5%`)
- **GGBS Slag Activity Index (SAI)** (`IS 16714:2018 Table 2 Note 2`, PDF p. 5):
  `SAI = (Compressive strength of 50:50 GGBS:OPC43 mortar cube / Control OPC43 mortar cube) * 100` (`>= 60%` at 7d, `>= 75%` at 28d).
- **Fly Ash Available Alkalis** (`IS 3812 Part 1:2013 Annex C-2`, PDF p. 11):
  `Equivalent Na2O (%) = Na2O (%) + 0.658 * K2O (%)` (`<= 1.5%`).
- **Admixture Bleeding & Relative Water Content** (`IS 9103:1999 Cl. 7.2.5.2 & Annex D-4`, PDF pp. 9–10, 15):
  `Relative water (%) = (avg_water_test / avg_water_ref) * 100`; `Bleeding (%) = (V_w / ((w / W) * s)) * 100`.
