"""Cartões de KPI largos em coluna única (texto em linha única, seguindo Gestalt)."""

from __future__ import annotations

import streamlit as st

from src.analytics.statistics import format_int, format_pct


def _wide_kpi_card_html(
    label: str,
    value_str: str,
    subtitle: str,
    hero: bool = False,
    alert: bool = False,
) -> str:
    card_cls = "pnp-kpi-card pnp-kpi-card--hero" if hero else "pnp-kpi-card"
    val_cls = "pnp-kpi-value pnp-kpi-value--alert" if alert else "pnp-kpi-value"
    return (
        f'<div class="{card_cls}">'
        f'<div class="pnp-kpi-main">'
        f'<span class="pnp-kpi-label">{label}</span>'
        f'<span class="{val_cls}">{value_str}</span>'
        f"</div>"
        f'<div class="pnp-kpi-sub">{subtitle}</div>'
        f"</div>"
    )


def render_cycle_kpi_column(kpis: dict[str, float | int]) -> None:
    """Renderiza o card síntese de Evasão/Conclusão em linha única seguido pelo card de Retenção."""
    start_year = int(kpis["start_year"])
    end_year = int(kpis["end_year"])
    period_label = f"{start_year}–{end_year}"
    evasao_str = format_pct(float(kpis["evasao_ciclo_pct"]))
    conclusao_str = format_pct(float(kpis["conclusao_ciclo_pct"]))

    summary_card_html = (
        '<div class="pnp-kpi-card pnp-kpi-card--hero pnp-kpi-card--narrative">'
        '<div class="pnp-kpi-sentence">'
        f"Entre os anos de <strong>{start_year}</strong> e <strong>{end_year}</strong>, "
        f'a taxa de evasão de ciclo foi de <span class="pnp-kpi-inline-val pnp-kpi-inline-val--alert">{evasao_str}</span> '
        f'enquanto a de conclusão de ciclo foi de <span class="pnp-kpi-inline-val">{conclusao_str}</span>'
        "</div>"
        "</div>"
    )

    retention_card_html = _wide_kpi_card_html(
        label=f"Retenção de Ciclo ({period_label})",
        value_str=format_pct(float(kpis["retencao_ciclo_pct"])),
        subtitle=(
            f"{format_int(int(kpis['retidos']))} matrículas retidas "
            f"(Não Conclusão total: {format_pct(float(kpis['nao_conclusao_pct']))})"
        ),
    )

    st.markdown(
        f'<div class="pnp-kpi-stack">{summary_card_html}{retention_card_html}</div>',
        unsafe_allow_html=True,
    )


def render_efficiency_kpi_card(kpis: dict[str, float | int]) -> None:
    """Renderiza card narrativo largo de Eficiência Acadêmica Média antes do gráfico de eficiência."""
    start_year = int(kpis["start_year"])
    end_year = int(kpis["end_year"])
    efic_str = format_pct(float(kpis["eficiencia_academica_pct"]))
    concluintes_str = format_int(int(kpis["concluintes"]))
    definitivos_str = format_int(int(kpis["concluintes"]) + int(kpis["evadidos"]))

    html = (
        '<div class="pnp-kpi-card pnp-kpi-card--hero pnp-kpi-card--narrative">'
        '<div class="pnp-kpi-sentence pnp-kpi-sentence--secondary">'
        f"Entre os anos de <strong>{start_year}</strong> e <strong>{end_year}</strong>, "
        f'o Índice de Eficiência Acadêmica média foi de '
        f'<span class="pnp-kpi-inline-val pnp-kpi-inline-val--secondary">{efic_str}</span> '
        f"— representando <strong>{concluintes_str}</strong> concluintes sobre "
        f"<strong>{definitivos_str}</strong> desfechos definitivos (concluintes + evadidos)."
        "</div>"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)
