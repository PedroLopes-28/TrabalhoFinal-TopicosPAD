"""Gráfico histórico de linhas: Conclusão vs. Não Conclusão de Ciclos."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.analytics.statistics import format_int, format_pct
from src.visualization.theme import PNP_COLORS, apply_pnp_theme


def build_historical_lines_chart(series_df: pd.DataFrame) -> go.Figure:
    """Constrói gráfico de linhas mostrando Concluindo vs. Não Concluindo Ciclos (%)."""
    fig = go.Figure()

    if series_df.empty:
        return apply_pnp_theme(fig, "Evolução Histórica de Conclusão vs. Não Conclusão de Ciclos")

    years = series_df["Ano"].tolist()
    concl = series_df["conclusao_ciclo_pct"].tolist()
    nao_concl = series_df["nao_conclusao_pct"].tolist()

    mean_concl = float(series_df["conclusao_ciclo_pct"].mean())
    mean_nao_concl = float(series_df["nao_conclusao_pct"].mean())

    concl_labels = [format_pct(v) for v in concl]
    nao_concl_labels = [format_pct(v) for v in nao_concl]

    concl_custom = [
        [format_pct(row["conclusao_ciclo_pct"]), format_int(row["concluintes"]), format_int(row["base_ciclo"])]
        for _, row in series_df.iterrows()
    ]
    nao_concl_custom = [
        [
            format_pct(row["nao_conclusao_pct"]),
            format_pct(row["evasao_ciclo_pct"]),
            format_pct(row["retencao_ciclo_pct"]),
            format_int(row["nao_concluintes"]),
        ]
        for _, row in series_df.iterrows()
    ]

    fig.add_trace(
        go.Scatter(
            x=years,
            y=concl,
            mode="lines+markers+text",
            name="Concluindo Ciclos (%)",
            text=concl_labels,
            textposition="top center",
            textfont={"size": 11, "color": PNP_COLORS["primary_blue"]},
            line={"color": PNP_COLORS["primary_blue"], "width": 3},
            marker={"size": 8, "color": PNP_COLORS["primary_blue"]},
            customdata=concl_custom,
            hovertemplate=(
                "<b>Ano %{x}</b><br>"
                "Concluindo Ciclos: <b>%{customdata[0]}</b><br>"
                "Concluintes: %{customdata[1]} de %{customdata[2]}<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=years,
            y=nao_concl,
            mode="lines+markers+text",
            name="Não Concluindo Ciclos — Evasão + Retenção (%)",
            text=nao_concl_labels,
            textposition="bottom center",
            textfont={"size": 11, "color": PNP_COLORS["coral_red"]},
            line={"color": PNP_COLORS["coral_red"], "width": 3},
            marker={"size": 8, "color": PNP_COLORS["coral_red"]},
            customdata=nao_concl_custom,
            hovertemplate=(
                "<b>Ano %{x}</b><br>"
                "Não Concluindo: <b>%{customdata[0]}</b><br>"
                "Evasão: %{customdata[1]} | Retenção: %{customdata[2]}<br>"
                "Matrículas não concluídas: %{customdata[3]}<extra></extra>"
            ),
        )
    )

    # Linhas de referência de média histórica (correção da crítica do documento)
    fig.add_hline(
        y=mean_concl,
        line_dash="dash",
        line_color=PNP_COLORS["primary_blue"],
        opacity=0.45,
        annotation_text=f"Média Conclusão: {format_pct(mean_concl)}",
        annotation_position="top left",
        annotation_font={"size": 11, "color": PNP_COLORS["primary_blue"]},
    )
    fig.add_hline(
        y=mean_nao_concl,
        line_dash="dot",
        line_color=PNP_COLORS["coral_red"],
        opacity=0.45,
        annotation_text=f"Média Não Conclusão: {format_pct(mean_nao_concl)}",
        annotation_position="bottom left",
        annotation_font={"size": 11, "color": PNP_COLORS["coral_red"]},
    )

    # Anotação contextual de storytelling para o choque pandêmico (2021-2022)
    if 2021 in years:
        row_2021 = series_df[series_df["Ano"] == 2021].iloc[0]
        fig.add_vrect(
            x0=2020.6,
            x1=2022.4,
            fillcolor=PNP_COLORS["amber"],
            opacity=0.08,
            layer="below",
            line_width=0,
        )
        fig.add_annotation(
            x=2021,
            y=float(row_2021["nao_conclusao_pct"]),
            text=(
                "Impacto COVID-19 (2021–2022):<br>"
                f"pico de não conclusão ({format_pct(float(row_2021['nao_conclusao_pct']))})"
            ),
            showarrow=True,
            arrowhead=2,
            ax=35,
            ay=-42,
            bgcolor=PNP_COLORS["white"],
            bordercolor=PNP_COLORS["amber"],
            borderwidth=1,
            font={"size": 11, "color": PNP_COLORS["text_dark"]},
        )

    fig.update_xaxes(dtick=1, title_text="Ano Base")
    fig.update_yaxes(range=[0, 105], ticksuffix="%", title_text="Participação no Ciclo (%)")

    return apply_pnp_theme(
        fig,
        title="Evolução Histórica: Alunos Concluindo vs. Não Concluindo Ciclos",
        subtitle=(
            "Série temporal em linhas com médias históricas de referência e destaque contextual "
            "para a oscilação pandêmica de 2021–2022"
        ),
        height=430,
    )
