"""Aggregate moisture and water absorption adjustments per IS 2386 (Part 3) and IS 10262:2019."""

from __future__ import annotations


def adjust_aggregate_for_moisture(
    mass_ssd_kg: float,
    absorption_pct: float,
    total_moisture_pct: float,
    round_mass: bool = True,
    moisture_basis: str = "oven_dry",
) -> tuple[float, float, str]:
    """Adjust SSD aggregate mass and net mixing water for actual field moisture state.

    Parameters
    ----------
    moisture_basis:
      - ``"oven_dry"`` (default): Consistent oven-dry mass basis per IS 2386 (Part 3) across all
        moisture states (Dry, Sub-SSD, SSD, Wet):
        ``M_od = M_ssd / (1 + A/100)`` and ``M_site = M_od * (1 + m_t/100)``.
        Net batch water adjustment is ``dW = M_ssd - M_site = M_od * (A - m_t)/100``.
      - ``"bis_annex_b_ssd"``: Reproduces the printed IS 10262:2019 Annex B-11 shortcut for wet
        aggregates where free moisture ``(m_t - A)%`` is multiplied by ``M_ssd`` directly.

    Returns (site_aggregate_mass_kg, water_delta_to_add_kg, moisture_state_label).
    """
    if moisture_basis not in ("oven_dry", "bis_annex_b_ssd"):
        raise ValueError(f"Unsupported moisture_basis '{moisture_basis}'.")

    if abs(total_moisture_pct - absorption_pct) <= 1e-9:
        m_site = float(round(mass_ssd_kg)) if round_mass else float(mass_ssd_kg)
        return m_site, 0.0, "SSD"

    if total_moisture_pct < absorption_pct:
        state_label = "Dry" if abs(total_moisture_pct) <= 1e-9 else "Partially Dry (Sub-SSD)"
        m_dry_raw = mass_ssd_kg / (1.0 + absorption_pct / 100.0)
        m_site_raw = m_dry_raw * (1.0 + total_moisture_pct / 100.0)
    else:
        state_label = "Wet (Free Moisture)"
        if moisture_basis == "bis_annex_b_ssd":
            free_moisture_pct = total_moisture_pct - absorption_pct
            m_site_raw = mass_ssd_kg * (1.0 + free_moisture_pct / 100.0)
        else:
            m_dry_raw = mass_ssd_kg / (1.0 + absorption_pct / 100.0)
            m_site_raw = m_dry_raw * (1.0 + total_moisture_pct / 100.0)

    if round_mass:
        m_site_out = float(round(m_site_raw))
        water_delta = float(round(mass_ssd_kg) - round(m_site_raw))
    else:
        m_site_out = float(m_site_raw)
        water_delta = float(mass_ssd_kg - m_site_raw)

    return m_site_out, water_delta, state_label
