"""Aplicação principal Streamlit — Painel Analítico da Plataforma Nilo Peçanha."""

from __future__ import annotations

from pathlib import Path
import sys

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics.indicators import (
    get_historical_completion_series,
    get_institution_ranking,
    get_overall_last_n_years_kpis,
    get_regional_indicators,
)
from src.analytics.statistics import summarize_regional_extremes
from src.data.loader import load_processed_cycles
from src.data.preprocessing import run_preprocessing
from src.storytelling.annotations import (
    render_filter_placeholder,
    render_guided_questions_banner,
    render_methodology_panel,
    render_regional_storytelling_summary,
)
from src.visualization.cards import render_cycle_kpi_column, render_efficiency_kpi_card
from src.visualization.composition import (
    build_regional_academic_index_chart,
    build_regional_completion_chart,
)
from src.visualization.historical import build_historical_lines_chart
from src.visualization.ranking import build_ranking_comparison_charts

st.set_page_config(
    page_title="PNP Analytics | Eficiência Acadêmica e Evasão de Ciclo",
    page_icon="📊",
    layout="wide",
)


def _load_styles() -> None:
    css_path = PROJECT_ROOT / "assets" / "styles.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


@st.cache_data(show_spinner="Carregando dados da Plataforma Nilo Peçanha...")
def _get_cycles_data():
    try:
        return load_processed_cycles()
    except FileNotFoundError:
        return run_preprocessing()


def main() -> None:
    _load_styles()
    df = _get_cycles_data()

    # Cabeçalho institucional (inspirado na aba Indicadores Acadêmicos -> Eficiência Acadêmica)
    st.markdown(
        """
        <div class="pnp-header">
            <div class="pnp-header-kicker">Plataforma Nilo Peçanha • Dados de Ensino • Indicadores Acadêmicos</div>
            <h1 class="pnp-header-title">Eficiência Acadêmica e Evasão de Ciclo na Rede Federal</h1>
            <div class="pnp-header-subtitle">
                Redesign focado em clareza visual (Gestalt), referências comparativas e storytelling orientado a decisões.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1. Primeira visão do usuário: coluna de KPIs largos (Evasão, Conclusão, Retenção)
    kpis_5y = get_overall_last_n_years_kpis(df, n_years=5)
    period_5y_label = f"{kpis_5y['start_year']}–{kpis_5y['end_year']}"
    render_cycle_kpi_column(kpis_5y)

    render_methodology_panel()
    render_guided_questions_banner()

    # Espaço reservado para filtro global de alcance de anos (sem widgets ativos nesta etapa)
    # Parâmetro preparado: year_range: tuple[int, int] | None = None
    year_range_slot = st.container()
    with year_range_slot:
        render_filter_placeholder(
            title="Alcance de Anos dos Gráficos",
            description=(
                "Área reservada para o seletor unificado de período (ex.: 2017–2025 ou recorte dos últimos 5 anos), "
                "sincronizando a série histórica, os rankings institucionais e os comparativos por região."
            ),
        )

    # 2. Gráfico de linhas histórico: Concluindo ciclos (%) vs. Não concluindo ciclos (%)
    st.markdown(
        '<div class="pnp-section-title">1. Trajetória Histórica de Conclusão vs. Não Conclusão de Ciclos</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="pnp-section-caption">'
        "Comparação temporal entre estudantes que concluem o ciclo e os que não concluem (evasão + retenção)."
        "</div>",
        unsafe_allow_html=True,
    )
    historical_df = get_historical_completion_series(df, year_range=None)
    st.plotly_chart(build_historical_lines_chart(historical_df), use_container_width=True)

    # Espaço reservado para filtro de escolha de instituições/faculdades no comparativo
    # Parâmetro preparado: selected_institutions: list[str] | None = None
    institution_filter_slot = st.container()
    with institution_filter_slot:
        render_filter_placeholder(
            title="Escolha de Instituições / Faculdades no Comparativo",
            description=(
                "Área reservada para seleção múltipla de instituições da Rede Federal no gráfico comparativo abaixo "
                "(ex.: filtrar apenas Institutos Federais, CEFETs ou faculdades específicas)."
            ),
        )

    # 3. Comparativo lado a lado: Top 5 Melhor Conclusão vs. Top 5 Pior Conclusão
    st.markdown(
        f'<div class="pnp-section-title">2. Comparativo Institucional: Melhores e Piores Taxas de Conclusão ({period_5y_label})</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="pnp-section-caption">'
        "Ranking lado a lado com escala compartilhada (0% a 100%) e linha de referência da média nacional."
        "</div>",
        unsafe_allow_html=True,
    )
    top_best, top_worst, nat_avg_inst = get_institution_ranking(
        df,
        top_n=5,
        n_years=5,
        year_range=None,
        institutions=None,
    )
    fig_best, fig_worst = build_ranking_comparison_charts(
        top_best=top_best,
        top_worst=top_worst,
        national_avg=nat_avg_inst,
        period_label=period_5y_label,
    )
    col_left, col_right = st.columns(2, gap="medium")
    with col_left:
        st.plotly_chart(fig_best, use_container_width=True)
    with col_right:
        st.plotly_chart(fig_worst, use_container_width=True)

    # 4. Perspectiva por Eixo (Região Geográfica) nos últimos 5 anos
    st.markdown(
        f'<div class="pnp-section-title">3. Desempenho por Eixo (Região Geográfica) nos Últimos 5 Anos ({period_5y_label})</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="pnp-section-caption">'
        "Análise regional da Taxa de Conclusão de Ciclo e do Índice de Eficiência Acadêmica no recorte recente."
        "</div>",
        unsafe_allow_html=True,
    )
    regional_df, nat_concl_reg, nat_efic_reg = get_regional_indicators(df, n_years=5, year_range=None)

    st.plotly_chart(
        build_regional_completion_chart(regional_df, nat_concl_reg, period_5y_label),
        use_container_width=True,
    )
    render_efficiency_kpi_card(kpis_5y)
    st.plotly_chart(
        build_regional_academic_index_chart(regional_df, nat_efic_reg, period_5y_label),
        use_container_width=True,
    )

    # 5. Texto de Storytelling automático sobre maior/menor eixo em conclusão e em índice acadêmico
    extremes = summarize_regional_extremes(regional_df)
    render_regional_storytelling_summary(extremes, period_5y_label)


if __name__ == "__main__":
    main()
