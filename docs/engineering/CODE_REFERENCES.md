# Code References Inventory — MixDesign Pro

## 1. Primary Reference Documents Inspected in `/references/`

| File | Standard | Full Title | Edition / Revision / Amendments Verified | Pages (PDF) | Scope Role in MixDesign Pro |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `references/IS_10262_2019.pdf` | **IS 10262 : 2019** | Concrete Mix Proportioning — Guidelines | Second Revision, January 2019 (Doc CED 02 (11290)) | 44 | Primary mix proportioning methodology for Ordinary/Standard (Sec 2), High Strength M65+ (Sec 3), SCC (Sec 4), Mass Concrete (Sec 5), Admixture selection (Annex G), and 6 solved examples (Annexes A–F). |
| `references/IS_456_2000.pdf` | **IS 456 : 2000** | Plain and Reinforced Concrete — Code of Practice | Fourth Revision, July 2000 (Reaffirmed 2005); Tenth Reprint April 2007 incl. Amend No. 1 (June 2001) & No. 2 (Sept 2005); plus Amend No. 3 (Aug 2007) bound at PDF pp. 18–20 | 114 | Governing durability limits (exposure, min/max cement, max w/c, cover, chlorides, sulphates, sea water, water quality), grades, workability, batching/curing, acceptance criteria, and Annex J (SCC). |
| `references/IS_383_2016.pdf` | **IS 383 : 2016** | Coarse and Fine Aggregate for Concrete — Specification | Third Revision, January 2016; plus Amendment No. 1 (Aug 2017) bound at PDF p. 22 | 22 | Aggregate classification, natural & manufactured aggregate utilization limits (Table 1), deleterious limits (Table 2), mechanical/shape limits, ASR test criteria, and grading zones/sieves (Tables 7–10). |
| `references/IS_9103_1999.pdf` | **IS 9103 : 1999** | Concrete Admixtures — Specification | First Revision, April 1999 (Reaffirmed 2004); plus Amend No. 1 (Jan 2003) & Amend No. 2 (Aug 2007) bound at PDF pp. 21–22 | 22 | Admixture types, physical performance limits (Tables 1A, 1B), chloride declarations, and batch uniformity limits (Table 2). |
| `references/IS_3812_Part1.pdf` | **IS 3812 (Part 1) : 2013** | Pulverized Fuel Ash — Specification, Part 1: For Use as Pozzolana in Cement, Cement Mortar and Concrete | Third Revision, May 2013 | 18 | Fly ash classification (Siliceous vs Calcareous), chemical/physical qualification limits (Tables 1 & 2), uniformity, and storage retesting limits. |
| `references/IS_16714_2018.pdf` | **IS 16714 : 2018** | Ground Granulated Blast Furnace Slag for Use in Cement, Mortar and Concrete — Specification | First Edition, April 2018 (Doc CED 02 (10875)) | 11 | GGBS chemical requirements & hydraulic moduli (Table 1), physical & Slag Activity Index limits (Table 2), moisture & glass content limits. |

> **Inventory Note:** No external lecture notes, Excel sheets, or standalone solved example PDFs exist in `/references/`. All 6 benchmark solved examples come from `IS 10262 : 2019` Annexes A–F.

---

## 2. Normatively Cross-Referenced Indian Standards (Status in `/references/`)

| Cross-Referenced Standard | Cited By | Status in `/references/` | Impact on MixDesign Pro |
| :--- | :--- | :--- | :--- |
| **IS 269 : 2015** (OPC 33/43/53) | IS 10262, IS 16714, IS 456, IS 9103 | **Missing** | Note: In 2015, IS 269 merged OPC 33, 43 (formerly IS 8112), and 53 (formerly IS 12269) into one standard. Specific gravity & 28-day strength must be user-supplied or defaulted per IS 10262 Fig. 1 notes. |
| **IS 1489 (Part 1 & 2) : 2015** (PPC) | IS 10262, IS 456 | **Missing** | Max pozzolana percentage limits referenced in `IS 456 Table 5 Note 1` cannot be independently verified from `/references/` alone. |
| **IS 455 : 1989** (PSC) | IS 456 | **Missing** | Max slag percentage limits referenced in `IS 456 Table 5 Note 1` and `Table 4 Note 6–7` cannot be independently verified from `/references/`. |
| **IS 15388 : 2003** (Silica Fume) | IS 10262, IS 456 Amend 2 | **Missing** | Silica fume chemical/physical qualification limits cannot be checked; only IS 456/IS 10262 dosage ranges (`5–10%`) are available. |
| **IS 1199 (Part 6) : 2018** (Fresh SCC tests) | IS 10262 | **Missing** | SCC test execution protocols (slump flow, L-box, V-funnel, sieve segregation) are summarized in IS 10262 Cl. 7.2, but full apparatus procedures are in IS 1199. |
| **IS 2386 (Parts 1–8) : 1963** (Aggregate tests) | IS 10262, IS 383, IS 456, IS 9103 | **Missing** | Test methods for SG, absorption, moisture, silt, flakiness/elongation, mechanical values, AAR; MixDesign Pro consumes user-input lab results. |
| **IS 516 : 1959** / **IS 9013** (Strength testing) | IS 456, IS 9103 | **Missing** | Lab cube testing procedures; MixDesign Pro uses strength inputs and acceptance rules in IS 456 Cl. 15–16. |
| **IS 3812 (Part 2) : 2013** (PFA as admixture) | IS 3812 Part 1 | **Missing** | Non-pozzolanic PFA (bottom/pond/mound ash) specification not available. |
| **IS 12089 : 1987** (Granulated slag) | IS 456 Cl. 5.2.2, IS 16714 | **Missing** | Superseded for direct concrete addition by `IS 16714:2018` (present in `/references/`). |
| **IS 8041, IS 8043, IS 12330, IS 12600, IS 6452, IS 6909** (Special cements) | IS 456 Cl. 5.1 | **Missing** | Special cements (RHPC, Hydrophobic, SRPC, LHPC, HAC, SSC) lack strength/w-c curves in IS 10262:2019 Fig. 1. |
| **IS 4031, IS 4032, IS 1727, IS 6925, IS 3025, IS 14959, IS 1343, IS 2 : 1960** | Multiple | **Missing** | Laboratory chemical/physical test methods and rounding rules (`IS 2:1960`). |
