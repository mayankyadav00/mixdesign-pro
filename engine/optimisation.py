"""Constrained multi-objective concrete mix optimisation using SciPy and Pareto filtering."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
from scipy.optimize import minimize

from engine.mix_design import calculate_mix_design
from engine.models import (
    MixDesignInput,
    MixDesignResult,
    OptimisationCandidate,
    OptimisationConfig,
    OptimisationResult,
)


def _evaluate_candidate(
    base_input: MixDesignInput,
    candidate_id: str,
    fly_ash_pct: float,
    ggbs_pct: float,
    water_red_pct: float,
    cem_inc_pct: float,
    config: OptimisationConfig | None = None,
    adm_min: float = 0.0,
    adm_max: float = 30.0,
) -> OptimisationCandidate | None:
    """Evaluate a single candidate parameter vector through the full IS 10262 engine."""
    fa_val = round(float(fly_ash_pct), 2)
    gg_val = round(float(ggbs_pct), 2)
    red_val = round(float(water_red_pct), 2)
    inc_val = round(float(cem_inc_pct), 2)
    total_scm = fa_val + gg_val + base_input.silica_fume_pct

    if total_scm > 75.0:
        return None
    if config is not None:
        if (
            fa_val < -1e-6
            or fa_val > config.max_fly_ash_pct + 1e-6
            or gg_val < -1e-6
            or gg_val > config.max_ggbs_pct + 1e-6
            or total_scm > config.max_total_scm_pct + 1e-6
            or red_val < adm_min - 1e-6
            or red_val > adm_max + 1e-6
            or inc_val < -1e-6
            or inc_val > config.allow_cementitious_increase_pct_max + 1e-6
        ):
            return None

    cand_input = replace(
        base_input,
        mix_name=candidate_id,
        fly_ash_pct=fa_val,
        ggbs_pct=gg_val,
        admixture_water_reduction_pct=red_val,
        cementitious_increase_pct=inc_val,
        round_intermediate_bis_style=False,
    )
    res = calculate_mix_design(cand_input)
    if not res.is_valid or res.durability is None:
        return None

    # Strictly require ALL three computational pillars (mathematical, code-limits, suitability)
    is_feasible = (
        res.mathematical_validity_status == "Valid"
        and res.code_compliance_status == "Pass"
        and res.material_suitability_status == "Pass"
        and res.durability.is_compliant
        and abs(res.volume_balance_error_m3) <= 0.005
    )
    return OptimisationCandidate(
        candidate_id=candidate_id,
        fly_ash_pct=cand_input.fly_ash_pct,
        ggbs_pct=cand_input.ggbs_pct,
        admixture_water_reduction_pct=cand_input.admixture_water_reduction_pct,
        cementitious_increase_pct=cand_input.cementitious_increase_pct,
        w_cm=res.final_w_cm,
        cement_kg_m3=res.cement_kg_m3,
        total_binder_kg_m3=res.total_cementitious_kg_m3,
        water_net_kg_m3=res.water_net_ssd_kg_m3,
        cost_inr_per_m3=res.total_cost_inr_per_m3,
        carbon_kgco2e_per_m3=res.total_carbon_kgco2e_per_m3,
        is_feasible=is_feasible,
        is_pareto_optimal=False,
        compliance_status=res.durability.overall_status,
        result=res,
        label=(
            "Theoretical feasible candidate (code + suitability Pass); laboratory trial validation mandatory"
            if is_feasible
            else f"Not feasible ({res.durability.overall_status}); unverified or non-compliant"
        ),
    )


def _compute_pareto_frontier(candidates: list[OptimisationCandidate]) -> list[OptimisationCandidate]:
    """Identify non-dominated feasible candidates minimizing (cost, carbon)."""
    feasible = [c for c in candidates if c.is_feasible]
    pareto: list[OptimisationCandidate] = []
    for c in feasible:
        dominated = any(
            (other.cost_inr_per_m3 <= c.cost_inr_per_m3 and other.carbon_kgco2e_per_m3 <= c.carbon_kgco2e_per_m3)
            and (other.cost_inr_per_m3 < c.cost_inr_per_m3 or other.carbon_kgco2e_per_m3 < c.carbon_kgco2e_per_m3)
            for other in feasible
        )
        if not dominated:
            c.is_pareto_optimal = True
            pareto.append(c)
    pareto.sort(key=lambda c: c.cost_inr_per_m3)
    return pareto


def optimise_mix(base_input: MixDesignInput, config: OptimisationConfig) -> OptimisationResult:
    """Run constrained SciPy optimisation + Pareto candidate generation.

    Decision variables:
      x[0] = fly_ash_pct in [0, max_fly_ash_pct]
      x[1] = ggbs_pct in [0, max_ggbs_pct]
      x[2] = admixture_water_reduction_pct in [min_red, max_red] (if admixture enabled)
      x[3] = cementitious_increase_pct in [0, allow_cementitious_increase_pct_max]
    """
    baseline = calculate_mix_design(base_input)
    candidates: list[OptimisationCandidate] = []
    infeasible_count = 0

    adm_enabled = base_input.admixture_type != "None" and base_input.admixture_dosage_pct > 0.0
    adm_min = 0.0 if not adm_enabled else config.min_admixture_water_reduction_pct
    adm_max = 0.0 if not adm_enabled else config.max_admixture_water_reduction_pct

    # 1. Generate structured grid candidates for Pareto exploration
    fa_steps = np.linspace(0.0, config.max_fly_ash_pct, 5)
    ggbs_steps = np.linspace(0.0, config.max_ggbs_pct, 5)
    red_steps = np.linspace(adm_min, adm_max, 3) if adm_max > adm_min else np.array([adm_min])

    idx = 1
    max_eval = max(config.grid_samples, 75)
    for fa in fa_steps:
        for gg in ggbs_steps:
            if fa + gg + base_input.silica_fume_pct > config.max_total_scm_pct + 1e-9:
                continue
            for red in red_steps:
                cem_inc = 10.0 if (fa >= 20.0 or gg >= 30.0) and config.allow_cementitious_increase_pct_max >= 10.0 else 0.0
                cand = _evaluate_candidate(
                    base_input,
                    f"OPT-{idx:03d}",
                    fa,
                    gg,
                    red,
                    cem_inc,
                    config=config,
                    adm_min=adm_min,
                    adm_max=adm_max,
                )
                idx += 1
                if cand is not None:
                    if cand.is_feasible:
                        candidates.append(cand)
                    else:
                        infeasible_count += 1
                else:
                    infeasible_count += 1
                if len(candidates) + infeasible_count >= max_eval:
                    break
            if len(candidates) + infeasible_count >= max_eval:
                break
        if len(candidates) + infeasible_count >= max_eval:
            break

    # 2. Continuous SciPy SLSQP refinement for the selected objective
    base_cost = max(baseline.total_cost_inr_per_m3, 1.0)
    base_carbon = max(baseline.total_carbon_kgco2e_per_m3, 1.0)

    def _objective(x: np.ndarray) -> float:
        fa, gg, red, inc = float(x[0]), float(x[1]), float(x[2]), float(x[3])
        total_scm = fa + gg + base_input.silica_fume_pct
        if total_scm > config.max_total_scm_pct + 1e-6:
            return 1e6 + 1e3 * (total_scm - config.max_total_scm_pct)
        cand = _evaluate_candidate(
            base_input,
            "SLSQP",
            fa,
            gg,
            red,
            inc,
            config=config,
            adm_min=adm_min,
            adm_max=adm_max,
        )
        if cand is None or not cand.is_feasible:
            return 1e6
        if config.objective == "min_cost":
            return cand.cost_inr_per_m3
        if config.objective == "min_carbon":
            return cand.carbon_kgco2e_per_m3
        w_c = float(config.balanced_cost_weight)
        return w_c * (cand.cost_inr_per_m3 / base_cost) + (1.0 - w_c) * (cand.carbon_kgco2e_per_m3 / base_carbon)

    x0 = np.array(
        [
            min(max(base_input.fly_ash_pct, 0.0), config.max_fly_ash_pct),
            min(max(base_input.ggbs_pct, 0.0), config.max_ggbs_pct),
            min(max(base_input.admixture_water_reduction_pct, adm_min), adm_max),
            min(max(base_input.cementitious_increase_pct, 0.0), config.allow_cementitious_increase_pct_max),
        ],
        dtype=float,
    )
    if x0[0] + x0[1] + base_input.silica_fume_pct > config.max_total_scm_pct:
        avail = max(0.0, config.max_total_scm_pct - base_input.silica_fume_pct)
        scale = avail / max(x0[0] + x0[1], 1e-9)
        x0[0] *= scale
        x0[1] *= scale

    bounds = [
        (0.0, config.max_fly_ash_pct),
        (0.0, config.max_ggbs_pct),
        (adm_min, adm_max),
        (0.0, config.allow_cementitious_increase_pct_max),
    ]
    constraints = [
        {
            "type": "ineq",
            "fun": lambda x: config.max_total_scm_pct - (x[0] + x[1] + base_input.silica_fume_pct),
        }
    ]

    try:
        opt_res = minimize(
            _objective,
            x0,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={"maxiter": 40, "ftol": 1e-3},
        )
        if opt_res.x is not None:
            slsqp_cand = _evaluate_candidate(
                base_input,
                "OPT-SLSQP",
                float(opt_res.x[0]),
                float(opt_res.x[1]),
                float(opt_res.x[2]),
                float(opt_res.x[3]),
                config=config,
                adm_min=adm_min,
                adm_max=adm_max,
            )
            if slsqp_cand is not None:
                if slsqp_cand.is_feasible:
                    candidates.append(slsqp_cand)
                else:
                    infeasible_count += 1
    except Exception:
        # Grid candidates still provide verified feasible Pareto points if SLSQP hits non-smooth rounding
        pass

    pareto = _compute_pareto_frontier(candidates)

    recommended: OptimisationCandidate | None = None
    if candidates:
        if config.objective == "min_cost":
            recommended = min(candidates, key=lambda c: c.cost_inr_per_m3)
        elif config.objective == "min_carbon":
            recommended = min(candidates, key=lambda c: c.carbon_kgco2e_per_m3)
        else:
            w_c = float(config.balanced_cost_weight)
            recommended = min(
                candidates,
                key=lambda c: w_c * (c.cost_inr_per_m3 / base_cost)
                + (1.0 - w_c) * (c.carbon_kgco2e_per_m3 / base_carbon),
            )

    notes = [
        "Optimisation varies SCM replacement and water reduction subject to IS 456:2000 durability and IS 10262:2019 limits.",
        "Strength constancy across binder chemistry changes is NOT assumed; all optimised mixes are theoretical candidates requiring laboratory strength validation.",
    ]

    return OptimisationResult(
        objective=config.objective,
        baseline=baseline,
        recommended_candidate=recommended,
        feasible_candidates=candidates,
        pareto_frontier=pareto,
        infeasible_count=infeasible_count,
        notes=notes,
    )
