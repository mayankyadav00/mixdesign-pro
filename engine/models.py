"""Typed data models for the MixDesign Pro engineering calculation engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal, Optional


MixMethodology = Literal["ordinary_standard", "high_strength", "scc", "mass_concrete"]
SiteControl = Literal["Good", "Fair"]
ExposureClass = Literal["Mild", "Moderate", "Severe", "Very severe", "Extreme"]
ConcreteCategory = Literal["Plain", "Reinforced"]
FineAggregateZone = Literal["Zone I", "Zone II", "Zone III", "Zone IV"]
AggregateShape = Literal[
    "Angular",
    "Sub-angular",
    "Gravel with some crushed particles",
    "Rounded gravel",
]
AdmixtureType = Literal[
    "None",
    "Plasticizer",
    "Superplasticizer - Normal",
    "Superplasticizer - Retarding",
    "Superplasticizer - PCE",
]
ComplianceState = Literal["Pass", "Fail", "Verification Required"]


@dataclass
class MixDesignInput:
    """Complete input specification for a concrete mix design calculation.

    All dimensional quantities follow SI / Indian Standard conventions:
    stress in N/mm2 (MPa), mass in kg/m3, volume in m3, length in mm,
    prices in INR/kg (or consistent currency/kg), and carbon in kgCO2e/kg.
    """

    # Project metadata
    project_name: str = "Untitled Mix Project"
    mix_name: str = "Trial Mix 1"
    methodology: MixMethodology = "ordinary_standard"

    # Design requirements
    grade: str = "M40"
    f_ck_mpa: Optional[float] = None
    std_dev_mode: Literal["assumed", "site_records"] = "assumed"
    site_std_dev_mpa: Optional[float] = None
    sample_strengths_mpa: Optional[list[float]] = None
    site_control: SiteControl = "Good"
    exposure: ExposureClass = "Severe"
    concrete_type: ConcreteCategory = "Reinforced"
    coastal_or_seawater: bool = False
    sulphate_class: Optional[int] = None  # 1..5 per IS 456 Table 4

    # Material properties
    cement_type: str = "OPC 43"  # OPC 33, OPC 43, OPC 53, PPC, PSC, Special
    cement_28d_strength_mpa: Optional[float] = None
    cement_sg: float = 3.15
    msa_mm: float = 20.0
    fine_aggregate_zone: FineAggregateZone = "Zone II"
    coarse_aggregate_shape: AggregateShape = "Angular"
    required_slump_mm: float = 75.0
    is_pumpable: bool = False
    pumpable_ca_reduction_pct: Optional[float] = None  # Up to 10% Ord/Std, 5% HSC

    coarse_aggregate_sg: float = 2.74
    fine_aggregate_sg: float = 2.65
    coarse_aggregate_absorption_pct: float = 0.5
    fine_aggregate_absorption_pct: float = 1.0
    coarse_aggregate_moisture_pct: float = 0.0  # total moisture %
    fine_aggregate_moisture_pct: float = 0.0    # total moisture %

    # Chemical admixture
    admixture_type: AdmixtureType = "Superplasticizer - Normal"
    admixture_dosage_pct: float = 1.0  # % by mass of total cementitious materials
    admixture_sg: float = 1.145
    admixture_water_reduction_pct: float = 23.0
    admixture_dry_content_pct: Optional[float] = None

    # Supplementary cementitious materials (% of total cementitious mass)
    fly_ash_pct: float = 0.0
    fly_ash_sg: float = 2.20
    ggbs_pct: float = 0.0
    ggbs_sg: float = 3.00
    silica_fume_pct: float = 0.0
    silica_fume_sg: float = 2.20
    cementitious_increase_pct: float = 0.0  # e.g. +10% trial increase per IS 10262 Cl. 5.4.1

    # Aggregates (SSD) & moisture basis
    aggregate_moisture_basis: Literal["oven_dry", "bis_annex_b_ssd"] = "oven_dry"

    # Air content & special overrides
    entrapped_air_pct: Optional[float] = None  # None -> lookup from IS 10262 table
    air_entrained: bool = False
    manual_w_c_override: Optional[float] = None
    hsc_table8_interpolation: Literal["step_up", "linear"] = "step_up"
    hsc_apply_table10_wc_slope: bool = True
    round_intermediate_bis_style: bool = False

    # SCC-specific inputs (only used when methodology == "scc")
    scc_initial_water_kg_m3: float = 190.0
    scc_powder_content_kg_m3: float = 520.0
    scc_fa_fines_lt_0_125mm_pct: float = 8.0
    scc_slump_flow_class: Literal["SF1", "SF2", "SF3"] = "SF3"
    scc_viscosity_class: Literal["V1", "V2"] = "V1"
    scc_segregation_class: Literal["SR1", "SR2"] = "SR1"

    # Unit costs (INR/kg)
    price_cement_per_kg: float = 7.6
    price_fly_ash_per_kg: float = 2.2
    price_ggbs_per_kg: float = 3.8
    price_silica_fume_per_kg: float = 22.0
    price_water_per_kg: float = 0.05
    price_fine_aggregate_per_kg: float = 1.4
    price_coarse_aggregate_per_kg: float = 1.15
    price_admixture_per_kg: float = 85.0

    # Embodied carbon factors (kgCO2e/kg)
    carbon_cement_per_kg: float = 0.86
    carbon_fly_ash_per_kg: float = 0.02
    carbon_ggbs_per_kg: float = 0.07
    carbon_silica_fume_per_kg: float = 0.03
    carbon_water_per_kg: float = 0.0003
    carbon_fine_aggregate_per_kg: float = 0.005
    carbon_coarse_aggregate_per_kg: float = 0.008
    carbon_admixture_per_kg: float = 1.10

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CalculationStep:
    """Single traceable step in the mix design calculation sheet."""

    step_number: int
    title: str
    formula: str
    substituted: str
    result_display: str
    units: str
    code_reference: str
    rule_classification: str
    notes: str = ""


@dataclass
class DurabilityCheckItem:
    """Individual code-based durability or specification check."""

    check_name: str
    calculated_value: str
    permissible_limit: str
    code_reference: str
    status: ComplianceState
    rule_classification: str
    details: str = ""


@dataclass
class DurabilityResult:
    """Aggregated durability and material suitability evaluation."""

    overall_status: ComplianceState
    is_compliant: bool
    code_compliance_status: ComplianceState = "Pass"
    material_suitability_status: ComplianceState = "Pass"
    checks: list[DurabilityCheckItem] = field(default_factory=list)
    suitability_checks: list[DurabilityCheckItem] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class MixDesignResult:
    """Complete output of the engineering calculation engine."""

    inputs: MixDesignInput
    is_valid: bool
    validation_errors: list[str] = field(default_factory=list)
    verification_flags: list[str] = field(default_factory=list)
    assumptions_applied: list[str] = field(default_factory=list)

    # Strength & w/c outputs
    f_ck_mpa: float = 0.0
    std_dev_s_mpa: float = 0.0
    x_factor_mpa: float = 0.0
    target_mean_strength_mpa: float = 0.0
    cube_wet_sieved_target_mpa: Optional[float] = None
    strength_based_w_c: Optional[float] = None
    durability_max_w_c: float = 0.0
    initial_adopted_w_c: float = 0.0
    final_w_cm: float = 0.0

    # Water & air
    entrapped_air_pct: float = 0.0
    water_base_50mm_kg_m3: float = 0.0
    water_after_shape_slump_kg_m3: float = 0.0
    water_net_ssd_kg_m3: float = 0.0
    admixture_water_kg_m3: float = 0.0
    batching_water_ssd_kg_m3: float = 0.0

    # Binder
    total_cementitious_kg_m3: float = 0.0
    cement_kg_m3: float = 0.0
    fly_ash_kg_m3: float = 0.0
    ggbs_kg_m3: float = 0.0
    silica_fume_kg_m3: float = 0.0
    admixture_kg_m3: float = 0.0

    # Aggregates (SSD)
    ca_volume_fraction_ref: Optional[float] = None
    ca_volume_fraction_adjusted: Optional[float] = None
    fa_volume_fraction_adjusted: Optional[float] = None
    coarse_aggregate_ssd_kg_m3: float = 0.0
    fine_aggregate_ssd_kg_m3: float = 0.0

    # Site-adjusted batching quantities
    water_to_add_site_kg_m3: float = 0.0
    coarse_aggregate_site_kg_m3: float = 0.0
    fine_aggregate_site_kg_m3: float = 0.0
    ca_moisture_state: str = "SSD"
    fa_moisture_state: str = "SSD"

    # Absolute volumes (m3 per 1 m3 concrete)
    volumes_m3: dict[str, float] = field(default_factory=dict)
    total_volume_m3: float = 0.0
    volume_balance_error_m3: float = 0.0

    # Ratios & fresh density
    mix_ratio_by_mass: str = ""
    fresh_density_ssd_kg_m3: float = 0.0
    scc_powder_kg_m3: Optional[float] = None
    scc_water_powder_vol_ratio: Optional[float] = None
    mass_mortar_content_m3: Optional[float] = None

    # Compliance, Status Breakdown, Cost & Carbon
    mathematical_validity_status: Literal["Valid", "Invalid"] = "Valid"
    code_compliance_status: ComplianceState = "Pass"
    material_suitability_status: ComplianceState = "Pass"
    lab_validation_status: str = "Required (Experimental Trial Mixes 1-4 Mandatory)"
    is_experimentally_validated: bool = False
    durability: Optional[DurabilityResult] = None
    total_cost_inr_per_m3: float = 0.0
    cost_breakdown_inr: dict[str, float] = field(default_factory=dict)
    total_carbon_kgco2e_per_m3: float = 0.0
    carbon_breakdown_kgco2e: dict[str, float] = field(default_factory=dict)
    binder_carbon_intensity: float = 0.0

    # Traceability
    calculation_steps: list[CalculationStep] = field(default_factory=list)
    disclaimer: str = (
        "THEORETICAL TRIAL MIX ONLY: Proportions calculated per IS 10262:2019 and IS 456:2000 "
        "do not guarantee field compressive strength. Laboratory trial mixes (Trials 1-4) and "
        "fresh/hardened testing are mandatory prior to structural placement."
    )


@dataclass
class OptimisationConfig:
    """Configuration for constrained concrete mix optimisation."""

    objective: Literal["min_cost", "min_carbon", "balanced"] = "balanced"
    balanced_cost_weight: float = 0.5
    max_fly_ash_pct: float = 35.0
    max_ggbs_pct: float = 50.0
    max_total_scm_pct: float = 55.0
    min_admixture_water_reduction_pct: float = 0.0
    max_admixture_water_reduction_pct: float = 30.0
    allow_cementitious_increase_pct_max: float = 15.0
    grid_samples: int = 36


@dataclass
class OptimisationCandidate:
    """Single evaluated candidate mix from optimisation."""

    candidate_id: str
    fly_ash_pct: float
    ggbs_pct: float
    admixture_water_reduction_pct: float
    cementitious_increase_pct: float
    w_cm: float
    cement_kg_m3: float
    total_binder_kg_m3: float
    water_net_kg_m3: float
    cost_inr_per_m3: float
    carbon_kgco2e_per_m3: float
    is_feasible: bool
    is_pareto_optimal: bool
    compliance_status: ComplianceState
    result: MixDesignResult
    label: str = "Theoretical candidate requiring laboratory strength validation"


@dataclass
class OptimisationResult:
    """Results of mix optimisation and Pareto frontier generation."""

    objective: str
    baseline: MixDesignResult
    recommended_candidate: Optional[OptimisationCandidate]
    feasible_candidates: list[OptimisationCandidate] = field(default_factory=list)
    pareto_frontier: list[OptimisationCandidate] = field(default_factory=list)
    infeasible_count: int = 0
    notes: list[str] = field(default_factory=list)
