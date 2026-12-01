"""Gráficos comparativos lado a lado: Top 5 Melhor vs. Top 5 Pior Conclusão de Ciclo."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.analytics.statistics import format_int, format_pct
from src.visualization.theme import PNP_COLORS, apply_pnp_theme


def _build_single_ranking_bar(
    df: pd.DataFrame,
    title: str,
    subtitle: str,
    bar_color: str,
    national_avg: float,
    ascending_plot: bool,
) -> go.Figure:
    """Cria gráfico de barras horizontais ordenado para ranking de instituições."""
    fig = go.Figure()
    if df.empty:
        return apply_pnp_theme(fig, title, subtitle, height=390, top_margin=115)

    ordered = df.sort_values("conclusao_ciclo_pct", ascending=ascending_plot).reset_index(drop=True)
    labels = [format_pct(float(v)) for v in ordered["conclusao_ciclo_pct"]]
    custom = [
        [
            row["Instituição (Nome)"],
            row["Região"],
            format_pct(float(row["conclusao_ciclo_pct"])),
            format_pct(float(row["eficiencia_academica_pct"])),
            format_int(int(row["base_ciclo"])),
        ]
        for _, row in ordered.iterrows()
    ]

    fig.add_trace(
        go.Bar(
            x=ordered["conclusao_ciclo_pct"],
            y=ordered["Instituicao"],
            orientation="h",
            marker_color=bar_color,
            text=labels,
            textposition="outside",
            textfont={"size": 11, "color": PNP_COLORS["text_dark"]},
            customdata=custom,
            hovertemplate=(
                "<b>%{y}</b> — %{customdata[0]}<br>"
                "Região: %{customdata[1]}<br>"
                "Conclusão de Ciclo: <b>%{customdata[2]}</b><br>"
                "Eficiência Acadêmica: %{customdata[3]}<br>"
                "Base do ciclo: %{customdata[4]} matrículas<extra></extra>"
            ),
            showlegend=False,
        )
    )

    fig.add_vline(
        x=national_avg,
        line_dash="dash",
        line_color=PNP_COLORS["slate_ref"],
        annotation_text=f"Média Nacional: {format_pct(national_avg)}",
        annotation_position="top right",
        annotation_font={"size": 11, "color": PNP_COLORS["slate_ref"]},
    )

    fig.update_xaxes(range=[0, 105], ticksuffix="%", title_text="Taxa de Conclusão de Ciclo (%)")
    fig.update_yaxes(title_text="")

    return apply_pnp_theme(fig, title, subtitle, height=390, top_margin=115)


def build_ranking_comparison_charts(
    top_best: pd.DataFrame,
    top_worst: pd.DataFrame,
    national_avg: float,
    period_label: str,
) -> tuple[go.Figure, go.Figure]:
    """Retorna o par de gráficos (Top 5 Melhor, Top 5 Pior) com mesma escala para comparação justa."""
    fig_best = _build_single_ranking_bar(
        df=top_best,
        title=f"Top 5 Instituições — Maior Conclusão de Ciclo ({period_label})",
        subtitle="Instituições com maior percentual de conclusão sobre o total do ciclo",
        bar_color=PNP_COLORS["primary_blue"],
        national_avg=national_avg,
        ascending_plot=True,
    )
    fig_worst = _build_single_ranking_bar(
        df=top_worst,
        title=f"Top 5 Instituições — Menor Conclusão de Ciclo ({period_label})",
        subtitle="Instituições com menor percentual de conclusão no mesmo período",
        bar_color=PNP_COLORS["coral_red"],
        national_avg=national_avg,
        ascending_plot=False,
    )
    return fig_best, fig_worst
