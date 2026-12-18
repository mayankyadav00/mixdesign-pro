"""Interactive Plotly visualizations for MixDesign Pro."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from components.theme import get_theme_palette
from engine.models import MixDesignResult, OptimisationResult


def _base_layout(fig: go.Figure, theme: str, title: str, height: int = 370) -> go.Figure:
    p = get_theme_palette(theme)
    fig.update_layout(
        template=p["plotly_template"],
        title=dict(text=title, font=dict(size=13, color=p["text"]), x=0.02, y=0.96),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=p["text"], family="Inter, Segoe UI, sans-serif", size=12),
        height=height,
        margin=dict(l=48, r=42, t=68, b=42),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0.0,
            font=dict(color=p["text"], size=11),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    fig.update_xaxes(
        gridcolor=p["grid"],
        zeroline=False,
        tickfont=dict(color=p["text"]),
        title_font=dict(color=p["text"]),
    )
    fig.update_yaxes(
        gridcolor=p["grid"],
        zeroline=False,
        tickfont=dict(color=p["text"]),
        title_font=dict(color=p["text"]),
    )
    return fig


def chart_mass_distribution(result: MixDesignResult, theme: str = "light") -> go.Figure:
    """Horizontal bar chart of SSD mix masses (kg/m3)."""
    p = get_theme_palette(theme)
    items = [
        ("Coarse Aggregate", result.coarse_aggregate_ssd_kg_m3),
        ("Fine Aggregate", result.fine_aggregate_ssd_kg_m3),
        ("OPC / Blended Cement", result.cement_kg_m3),
        ("Water (Net SSD)", result.water_net_ssd_kg_m3),
    ]
    if result.fly_ash_kg_m3 > 0:
        items.append(("Fly Ash", result.fly_ash_kg_m3))
    if result.ggbs_kg_m3 > 0:
        items.append(("GGBS", result.ggbs_kg_m3))
    if result.silica_fume_kg_m3 > 0:
        items.append(("Silica Fume", result.silica_fume_kg_m3))
    if result.admixture_kg_m3 > 0:
        items.append(("Chemical Admixture", result.admixture_kg_m3))

    df = pd.DataFrame(items, columns=["Material", "Mass (kg/m3)"]).sort_values("Mass (kg/m3)", ascending=True)
    max_val = float(df["Mass (kg/m3)"].max()) if not df.empty else 100.0
    fig = go.Figure(
        go.Bar(
            x=df["Mass (kg/m3)"],
            y=df["Material"],
            orientation="h",
            marker_color=p["accent"],
            text=[f"{v:.1f} kg" for v in df["Mass (kg/m3)"]],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=p["text"]),
        )
    )
    fig = _base_layout(fig, theme, "Material Distribution by Mass (SSD, kg/m³)", height=360)
    fig.update_xaxes(range=[0, max_val * 1.24], title_text="Mass (kg/m³)")
    return fig


def chart_volume_distribution(result: MixDesignResult, theme: str = "light") -> go.Figure:
    """Donut chart of absolute volume fractions (1.000 m3 balance)."""
    p = get_theme_palette(theme)
    labels = [k for k, v in result.volumes_m3.items() if v > 0]
    values = [v for v in result.volumes_m3.values() if v > 0]
    palette = ["#0F766E", "#0D9488", "#334155", "#64748B", "#0284C7", "#D97706", "#475569", "#94A3B8"]
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.50,
            marker=dict(colors=palette[: len(labels)]),
            textinfo="percent",
            textposition="outside",
            textfont=dict(color=p["text"]),
            hovertemplate="%{label}: %{value:.4f} m³ (%{percent})<extra></extra>",
        )
    )
    fig = _base_layout(fig, theme, f"Absolute Volume Balance ({result.total_volume_m3:.4f} m³)", height=360)
    fig.update_layout(
        margin=dict(l=20, r=140, t=56, b=24),
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.02,
            font=dict(color=p["text"], size=11),
        ),
    )
    return fig


def chart_comparison_bars(results: list[MixDesignResult], metric: str, theme: str = "light") -> go.Figure:
    """Side-by-side comparison bar chart across mixes."""
    p = get_theme_palette(theme)
    names = [f"{r.inputs.mix_name} ({r.inputs.grade})" for r in results]
    if metric == "cost":
        vals = [r.total_cost_inr_per_m3 for r in results]
        title = "Material Cost (INR/m³)"
        unit = "INR/m³"
    elif metric == "carbon":
        vals = [r.total_carbon_kgco2e_per_m3 for r in results]
        title = "Embodied Carbon (kgCO₂e/m³)"
        unit = "kgCO₂e/m³"
    else:
        vals = [r.cement_kg_m3 for r in results]
        title = "OPC / Blended Cement (kg/m³)"
        unit = "kg/m³"

    max_v = max(vals) if vals else 1.0
    fig = go.Figure(
        go.Bar(
            x=names,
            y=vals,
            marker_color=p["accent"],
            text=[f"{v:.1f}" for v in vals],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=p["text"]),
        )
    )
    fig = _base_layout(fig, theme, title, height=360)
    fig.update_yaxes(title_text=unit, range=[0, max_v * 1.18])
    return fig


def chart_pareto_frontier(opt: OptimisationResult, theme: str = "light") -> go.Figure:
    """Interactive Cost vs Embodied Carbon Pareto frontier chart."""
    p = get_theme_palette(theme)
    feasible = [c for c in opt.feasible_candidates if not c.is_pareto_optimal]
    pareto = opt.pareto_frontier

    fig = go.Figure()
    if feasible:
        fig.add_trace(
            go.Scatter(
                x=[c.cost_inr_per_m3 for c in feasible],
                y=[c.carbon_kgco2e_per_m3 for c in feasible],
                mode="markers",
                name="Feasible Candidates",
                marker=dict(size=8, color="#64748B", opacity=0.7),
                text=[f"{c.candidate_id} | FA {c.fly_ash_pct:.0f}% | GGBS {c.ggbs_pct:.0f}%" for c in feasible],
                hovertemplate="%{text}<br>Cost: ₹%{x:.1f}/m³<br>Carbon: %{y:.1f} kgCO₂e/m³<extra></extra>",
            )
        )
    if pareto:
        fig.add_trace(
            go.Scatter(
                x=[c.cost_inr_per_m3 for c in pareto],
                y=[c.carbon_kgco2e_per_m3 for c in pareto],
                mode="lines+markers",
                name="Pareto Frontier",
                line=dict(color=p["accent"], width=2.5),
                marker=dict(size=10, color=p["accent"]),
                text=[f"{c.candidate_id} | FA {c.fly_ash_pct:.0f}% | GGBS {c.ggbs_pct:.0f}%" for c in pareto],
                hovertemplate="%{text}<br>Cost: ₹%{x:.1f}/m³<br>Carbon: %{y:.1f} kgCO₂e/m³<extra></extra>",
            )
        )
    fig.add_trace(
        go.Scatter(
            x=[opt.baseline.total_cost_inr_per_m3],
            y=[opt.baseline.total_carbon_kgco2e_per_m3],
            mode="markers",
            name="Baseline Mix",
            marker=dict(size=12, color="#D97706", symbol="diamond"),
        )
    )
    if opt.recommended_candidate:
        rc = opt.recommended_candidate
        fig.add_trace(
            go.Scatter(
                x=[rc.cost_inr_per_m3],
                y=[rc.carbon_kgco2e_per_m3],
                mode="markers",
                name=f"Recommended ({opt.objective})",
                marker=dict(size=14, color="#16A34A", symbol="star"),
            )
        )
    fig = _base_layout(fig, theme, "Cost vs. Embodied Carbon Pareto Frontier (Feasible Mixes)", height=430)
    fig.update_xaxes(title_text="Material Cost (INR / m³)")
    fig.update_yaxes(title_text="Estimated Embodied Carbon (kgCO₂e / m³)")
    return fig


def chart_sensitivity_lines(df: pd.DataFrame, x_label: str, theme: str = "light") -> tuple[go.Figure, go.Figure]:
    """Return dual figures: (Cost & Carbon vs param, Mass quantities vs param)."""
    p = get_theme_palette(theme)
    fig1 = go.Figure()
    fig1.add_trace(
        go.Scatter(
            x=df["parameter_value"],
            y=df["cost_inr_per_m3"],
            name="Cost (INR/m³)",
            mode="lines+markers",
            line=dict(color=p["accent"], width=2.5),
            yaxis="y1",
        )
    )
    fig1.add_trace(
        go.Scatter(
            x=df["parameter_value"],
            y=df["carbon_kgco2e_per_m3"],
            name="Embodied Carbon (kgCO₂e/m³)",
            mode="lines+markers",
            line=dict(color="#D97706", width=2.5, dash="dash"),
            yaxis="y2",
        )
    )
    fig1 = _base_layout(fig1, theme, f"Cost & Carbon vs. {x_label}", height=380)
    fig1.update_layout(
        margin=dict(l=52, r=56, t=72, b=52),
        yaxis=dict(title="Cost (INR/m³)", tickfont=dict(color=p["text"]), title_font=dict(color=p["text"])),
        yaxis2=dict(
            title="Embodied Carbon (kgCO₂e/m³)",
            overlaying="y",
            side="right",
            showgrid=False,
            tickfont=dict(color=p["text"]),
            title_font=dict(color=p["text"]),
        ),
    )
    fig1.update_xaxes(title_text=x_label)

    fig2 = px.line(
        df,
        x="parameter_value",
        y=["cement_kg_m3", "total_binder_kg_m3", "water_kg_m3"],
        markers=True,
        labels={"value": "Quantity (kg/m³)", "parameter_value": x_label, "variable": ""},
    )
    fig2 = _base_layout(fig2, theme, f"Binder & Water vs. {x_label}", height=380)
    fig2.update_layout(margin=dict(l=52, r=30, t=72, b=52))
    return fig1, fig2
