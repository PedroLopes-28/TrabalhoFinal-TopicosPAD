"""Cartões de KPI seguindo os princípios de Gestalt (proximidade, região comum e similaridade)."""

from __future__ import annotations

import streamlit as st

from src.analytics.statistics import format_int, format_pct


def _kpi_card_html(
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
        f'<div class="pnp-kpi-label">{label}</div>'
        f'<div class="{val_cls}">{value_str}</div>'
        f'<div class="pnp-kpi-sub">{subtitle}</div>'
        f"</div>"
    )


def render_kpi_row(kpis: dict[str, float | int]) -> None:
    """Renderiza a faixa unificada de KPIs dos últimos 5 anos com destaque inicial para Evasão de Ciclo."""
    period_label = f"{kpis['start_year']}–{kpis['end_year']}"
    col1, col2, col3, col4 = st.columns([1.2, 1.0, 1.0, 1.0], gap="medium")

    with col1:
        st.markdown(
            _kpi_card_html(
                label=f"Evasão de Ciclo ({period_label}) — Destaque",
                value_str=format_pct(float(kpis["evasao_ciclo_pct"])),
                subtitle=(
                    f"{format_int(int(kpis['evadidos']))} matrículas evadidas "
                    f"de {format_int(int(kpis['base_ciclo']))} em ciclo encerrado/retido"
                ),
                hero=True,
                alert=True,
            ),
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            _kpi_card_html(
                label=f"Conclusão de Ciclo ({period_label})",
                value_str=format_pct(float(kpis["conclusao_ciclo_pct"])),
                subtitle=f"{format_int(int(kpis['concluintes']))} matrículas concluídas",
            ),
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            _kpi_card_html(
                label=f"Retenção de Ciclo ({period_label})",
                value_str=format_pct(float(kpis["retencao_ciclo_pct"])),
                subtitle=(
                    f"{format_int(int(kpis['retidos']))} matrículas retidas "
                    f"(Não Conclusão total: {format_pct(float(kpis['nao_conclusao_pct']))})"
                ),
            ),
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            _kpi_card_html(
                label=f"Eficiência Acadêmica ({period_label})",
                value_str=format_pct(float(kpis["eficiencia_academica_pct"])),
                subtitle="Proporção de concluintes sobre (concluintes + evadidos)",
            ),
            unsafe_allow_html=True,
        )
