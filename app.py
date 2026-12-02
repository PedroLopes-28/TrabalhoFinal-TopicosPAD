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


def _format_period_label(start_year: int, end_year: int) -> str:
    return f"{start_year}" if start_year == end_year else f"{start_year}–{end_year}"


def main() -> None:
    _load_styles()
    df = _get_cycles_data()

    min_available_year = int(df["Ano"].min())
    max_available_year = int(df["Ano"].max())
    default_start_year = max(min_available_year, max_available_year - 4)

    if "year_range_slider" not in st.session_state:
        st.session_state["year_range_slider"] = (default_start_year, max_available_year)

    # Cabeçalho institucional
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

    # -------------------------------------------------------------------------
    # FILTRO GLOBAL: Alcance de Anos (sincroniza KPIs, gráficos e storytelling)
    # -------------------------------------------------------------------------
    with st.container(border=True):
        col_slider, col_btn_5y, col_btn_all = st.columns([6, 1.5, 1.5], vertical_alignment="bottom")

        with col_btn_5y:
            if st.button("Últimos 5 anos", use_container_width=True, help="Restaurar recorte recente padrão"):
                st.session_state["year_range_slider"] = (default_start_year, max_available_year)

        with col_btn_all:
            if st.button("Série completa", use_container_width=True, help="Exibir todos os anos disponíveis"):
                st.session_state["year_range_slider"] = (min_available_year, max_available_year)

        with col_slider:
            selected_year_range: tuple[int, int] = st.slider(
                "Alcance de Anos dos Gráficos e Indicadores",
                min_value=min_available_year,
                max_value=max_available_year,
                key="year_range_slider",
                help="Sincroniza os indicadores consolidados, a trajetória histórica, os rankings institucionais e os comparativos regionais.",
            )

    period_label = _format_period_label(selected_year_range[0], selected_year_range[1])
    is_default_5y = selected_year_range == (default_start_year, max_available_year)
    period_context_text = (
        f"nos Últimos 5 Anos ({period_label})"
        if is_default_5y
        else f"no Período Selecionado ({period_label})"
    )

    # 1. Primeira visão do usuário: coluna de KPIs largos (Evasão, Conclusão, Retenção)
    kpis_scoped = get_overall_last_n_years_kpis(df, year_range=selected_year_range)
    render_cycle_kpi_column(kpis_scoped)

    render_methodology_panel()
    render_guided_questions_banner()

    # 2. Gráfico de linhas histórico: Concluindo ciclos (%) vs. Não concluindo ciclos (%)
    st.markdown(
        f'<div class="pnp-section-title">1. Trajetória Histórica de Conclusão vs. Não Conclusão de Ciclos ({period_label})</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="pnp-section-caption">'
        "Comparação temporal entre estudantes que concluem o ciclo e os que não concluem (evasão + retenção)."
        "</div>",
        unsafe_allow_html=True,
    )
    historical_df = get_historical_completion_series(df, year_range=selected_year_range)
    if len(historical_df) == 1:
        st.info(
            f"Apenas o ano de **{period_label}** está selecionado. Amplie o alcance de anos acima para visualizar a linha de tendência temporal."
        )
    st.plotly_chart(build_historical_lines_chart(historical_df), use_container_width=True)

    # -------------------------------------------------------------------------
    # FILTRO DO COMPARATIVO INSTITUCIONAL: Região e Escolha de Instituições
    # -------------------------------------------------------------------------
    st.markdown(
        f'<div class="pnp-section-title">2. Comparativo Institucional: Melhores e Piores Taxas de Conclusão ({period_label})</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="pnp-section-caption">'
        "Ranking lado a lado com escala compartilhada (0% a 100%) e linha de referência da média nacional."
        "</div>",
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        inst_catalog = (
            df[["Instituicao", "Instituição (Nome)", "Região"]]
            .drop_duplicates()
            .sort_values("Instituicao")
        )

        col_reg_filter, col_inst_filter = st.columns([1, 2.5])

        with col_reg_filter:
            available_regions = sorted(inst_catalog["Região"].dropna().unique().tolist())
            selected_regions = st.multiselect(
                "Filtrar por Região (opcional)",
                options=available_regions,
                default=[],
                placeholder="Todas as regiões",
                help="Restringe a lista de instituições e o ranking às regiões selecionadas.",
            )

        filtered_catalog = (
            inst_catalog[inst_catalog["Região"].isin(selected_regions)]
            if selected_regions
            else inst_catalog
        )

        # Mapeia rótulo amigável ("SIGLA — Nome completo") para a sigla esperada pelo dataframe
        label_to_sigla = {
            f"{row['Instituicao']} — {row['Instituição (Nome)']}": row["Instituicao"]
            for _, row in filtered_catalog.iterrows()
        }

        with col_inst_filter:
            selected_labels = st.multiselect(
                "Escolha de Instituições / Faculdades no Comparativo",
                options=list(label_to_sigla.keys()),
                default=[],
                placeholder="Todas as instituições (exibindo Top 5 melhores e Top 5 piores)",
                help="Selecione instituições específicas para comparar suas taxas de conclusão com a média nacional.",
            )

        if selected_labels:
            selected_institutions: list[str] | None = [label_to_sigla[lbl] for lbl in selected_labels]
        elif selected_regions:
            selected_institutions = filtered_catalog["Instituicao"].tolist()
        else:
            selected_institutions = None

    top_best, top_worst, nat_avg_inst = get_institution_ranking(
        df,
        top_n=5,
        year_range=selected_year_range,
        institutions=selected_institutions,
    )

    if top_best.empty:
        st.warning("Nenhuma instituição com base de ciclo válida foi encontrada para os filtros selecionados.")
    else:
        if selected_institutions is not None and len(selected_institutions) <= 5:
            st.caption(
                f"Exibindo as {len(top_best)} instituições filtradas ordenadas da maior para a menor taxa de conclusão frente à média nacional."
            )
        fig_best, fig_worst = build_ranking_comparison_charts(
            top_best=top_best,
            top_worst=top_worst,
            national_avg=nat_avg_inst,
            period_label=period_label,
        )
        col_left, col_right = st.columns(2, gap="medium")
        with col_left:
            st.plotly_chart(fig_best, use_container_width=True)
        with col_right:
            st.plotly_chart(fig_worst, use_container_width=True)

    # 4. Perspectiva por Eixo (Região Geográfica)
    st.markdown(
        f'<div class="pnp-section-title">3. Desempenho por Eixo (Região Geográfica) {period_context_text}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="pnp-section-caption">'
        "Análise regional da Taxa de Conclusão de Ciclo e do Índice de Eficiência Acadêmica no recorte selecionado."
        "</div>",
        unsafe_allow_html=True,
    )
    regional_df, nat_concl_reg, nat_efic_reg = get_regional_indicators(
        df, year_range=selected_year_range
    )

    st.plotly_chart(
        build_regional_completion_chart(regional_df, nat_concl_reg, period_label),
        use_container_width=True,
    )
    render_efficiency_kpi_card(kpis_scoped)
    st.plotly_chart(
        build_regional_academic_index_chart(regional_df, nat_efic_reg, period_label),
        use_container_width=True,
    )

    # 5. Texto de Storytelling automático sobre maior/menor eixo em conclusão e em índice acadêmico
    extremes = summarize_regional_extremes(regional_df)
    render_regional_storytelling_summary(extremes, period_label)


if __name__ == "__main__":
    main()
