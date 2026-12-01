"""Gráficos por eixo (Região geográfica) nos últimos 5 anos: Conclusão e Índice Acadêmico."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.analytics.statistics import format_int, format_pct
from src.visualization.theme import PNP_COLORS, apply_pnp_theme


def build_regional_completion_chart(
    regional_df: pd.DataFrame,
    national_avg: float,
    period_label: str,
) -> go.Figure:
    """Constrói gráfico de Taxa de Conclusão de Ciclo por Região geográfica."""
    fig = go.Figure()
    if regional_df.empty:
        return apply_pnp_theme(fig, "Taxa de Conclusão de Ciclo por Região")

    ordered = regional_df.sort_values("conclusao_ciclo_pct", ascending=False).reset_index(drop=True)
    colors = [
        PNP_COLORS["primary_blue"] if val >= national_avg else "#6C9AE8"
        for val in ordered["conclusao_ciclo_pct"]
    ]
    labels = [format_pct(float(v)) for v in ordered["conclusao_ciclo_pct"]]
    custom = [
        [
            format_pct(float(row["conclusao_ciclo_pct"])),
            format_pct(float(row["evasao_ciclo_pct"])),
            format_pct(float(row["retencao_ciclo_pct"])),
            format_int(int(row["base_ciclo"])),
        ]
        for _, row in ordered.iterrows()
    ]

    fig.add_trace(
        go.Bar(
            x=ordered["Região"],
            y=ordered["conclusao_ciclo_pct"],
            marker_color=colors,
            text=labels,
            textposition="outside",
            textfont={"size": 12, "color": PNP_COLORS["text_dark"]},
            customdata=custom,
            hovertemplate=(
                "<b>Região %{x}</b><br>"
                "Conclusão de Ciclo: <b>%{customdata[0]}</b><br>"
                "Evasão: %{customdata[1]} | Retenção: %{customdata[2]}<br>"
                "Base do ciclo: %{customdata[3]} matrículas<extra></extra>"
            ),
            showlegend=False,
        )
    )

    fig.add_hline(
        y=national_avg,
        line_dash="dash",
        line_color=PNP_COLORS["slate_ref"],
        annotation_text=f"Média Nacional: {format_pct(national_avg)}",
        annotation_position="top right",
        annotation_font={"size": 11, "color": PNP_COLORS["slate_ref"]},
    )

    fig.update_xaxes(title_text="Eixo (Região Geográfica)")
    fig.update_yaxes(range=[0, 100], ticksuffix="%", title_text="Taxa de Conclusão de Ciclo (%)")

    return apply_pnp_theme(
        fig,
        title=f"Taxa de Conclusão de Ciclo por Região ({period_label})",
        subtitle="Azul escuro indica regiões acima da média nacional no período",
        height=400,
        top_margin=115,
    )


def build_regional_academic_index_chart(
    regional_df: pd.DataFrame,
    national_avg: float,
    period_label: str,
) -> go.Figure:
    """Constrói gráfico de Índice de Eficiência Acadêmica por Região geográfica."""
    fig = go.Figure()
    if regional_df.empty:
        return apply_pnp_theme(fig, "Índice de Eficiência Acadêmica por Região")

    ordered = regional_df.sort_values("eficiencia_academica_pct", ascending=False).reset_index(
        drop=True
    )
    colors = [
        PNP_COLORS["dark_blue"] if val >= national_avg else PNP_COLORS["amber"]
        for val in ordered["eficiencia_academica_pct"]
    ]
    labels = [format_pct(float(v)) for v in ordered["eficiencia_academica_pct"]]
    custom = [
        [
            format_pct(float(row["eficiencia_academica_pct"])),
            format_pct(float(row["conclusao_ciclo_pct"])),
            format_pct(float(row["evasao_ciclo_pct"])),
            format_int(int(row["concluintes"])),
            format_int(int(row["evadidos"])),
        ]
        for _, row in ordered.iterrows()
    ]

    fig.add_trace(
        go.Bar(
            x=ordered["Região"],
            y=ordered["eficiencia_academica_pct"],
            marker_color=colors,
            text=labels,
            textposition="outside",
            textfont={"size": 12, "color": PNP_COLORS["text_dark"]},
            customdata=custom,
            hovertemplate=(
                "<b>Região %{x}</b><br>"
                "Índice de Eficiência Acadêmica: <b>%{customdata[0]}</b><br>"
                "Conclusão de Ciclo: %{customdata[1]} | Evasão: %{customdata[2]}<br>"
                "Concluintes: %{customdata[3]} | Evadidos: %{customdata[4]}<extra></extra>"
            ),
            showlegend=False,
        )
    )

    fig.add_hline(
        y=national_avg,
        line_dash="dash",
        line_color=PNP_COLORS["slate_ref"],
        annotation_text=f"Média Nacional: {format_pct(national_avg)}",
        annotation_position="top right",
        annotation_font={"size": 11, "color": PNP_COLORS["slate_ref"]},
    )

    fig.update_xaxes(title_text="Eixo (Região Geográfica)")
    fig.update_yaxes(
        range=[0, 100], ticksuffix="%", title_text="Índice de Eficiência Acadêmica (%)"
    )

    return apply_pnp_theme(
        fig,
        title=f"Índice de Eficiência Acadêmica por Região ({period_label})",
        subtitle="Relação entre concluintes e o total de desfechos definitivos (concluintes + evadidos)",
        height=400,
        top_margin=115,
    )
