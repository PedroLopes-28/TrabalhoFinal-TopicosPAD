"""Anotações narrativas, metodologia formal e espaços reservados de filtros."""

from __future__ import annotations

import streamlit as st

from src.analytics.statistics import format_pct


def render_methodology_panel() -> None:
    """Exibe definição formal das fórmulas dos indicadores (corrige ausência metodológica)."""
    with st.expander("Metodologia e Fórmulas dos Indicadores (Plataforma Nilo Peçanha)"):
        st.markdown(
            """
            Todos os indicadores exibidos neste painel utilizam **precisão padronizada de duas casas decimais (`0,00%`)**
            sobre os dados oficiais de `SituacaoMatricula.csv` da Rede Federal (2017–2025):

            - **Base do Ciclo (`Base`)** = `Concluintes + Evadidos + Retidos` *(matrículas com desfecho ou retenção no fluxo; exclui matrículas regulares `Em curso / Em fluxo`)*.
            - **Evasão de Ciclo (%)** = `(Evadidos / Base) × 100`
            - **Conclusão de Ciclo (%)** = `(Concluintes / Base) × 100`
            - **Retenção de Ciclo (%)** = `(Retidos / Base) × 100`
            - **Não Conclusão Total (%)** = `((Evadidos + Retidos) / Base) × 100 = 100% − Conclusão de Ciclo (%)`
            - **Índice de Eficiência Acadêmica (%)** = `(Concluintes / (Concluintes + Evadidos)) × 100`
              *(equivalente na metodologia da PNP a `Conclusão + (Retenção × Conclusão / (Conclusão + Evasão))`, estimando a conversão final descontando a retenção).*
            """
        )


def render_guided_questions_banner() -> None:
    """Apresenta perguntas norteadoras para gestores, pesquisadores e órgãos de controle."""
    st.markdown(
        """
        <div class="pnp-story-box">
            <h4>Perguntas norteadoras da análise (Gestores, Pesquisadores e MEC/TCU)</h4>
            • Qual a parcela de estudantes em ciclo que tem <b>evadido nos últimos anos</b> e como a <b>não conclusão</b> evoluiu frente às conclusões desde 2017?<br>
            • Como o choque da pandemia de <b>COVID-19 (2021–2022)</b> alterou a retenção e a conclusão de ciclos?<br>
            • Quais instituições lideram e quais enfrentam maior gargalo na <b>conclusão de ciclo</b>?<br>
            • Quais <b>eixos regionais</b> concentram os maiores e menores desempenhos em conclusão e eficiência acadêmica?
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_filter_placeholder(title: str, description: str) -> None:
    """Reserva espaço visual no layout para inclusão futura de filtros sincronizados."""
    st.markdown(
        f"""
        <div class="pnp-filter-placeholder">
            <strong>[Espaço reservado para filtro futuro] {title}</strong><br>
            <span>{description}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_regional_storytelling_summary(
    extremes: dict[str, str | float],
    period_label: str,
) -> None:
    """Exibe texto analítico destacando maior/menor eixo em conclusão e em índice acadêmico."""
    if not extremes:
        return

    max_concl_reg = extremes["max_conclusao_regiao"]
    max_concl_val = format_pct(float(extremes["max_conclusao_pct"]))
    min_concl_reg = extremes["min_conclusao_regiao"]
    min_concl_val = format_pct(float(extremes["min_conclusao_pct"]))
    min_concl_ret = format_pct(float(extremes["min_conclusao_retencao_pct"]))

    max_efic_reg = extremes["max_eficiencia_regiao"]
    max_efic_val = format_pct(float(extremes["max_eficiencia_pct"]))
    min_efic_reg = extremes["min_eficiencia_regiao"]
    min_efic_val = format_pct(float(extremes["min_eficiencia_pct"]))
    min_efic_evasao = format_pct(float(extremes["min_eficiencia_evasao_pct"]))

    amp_concl = f"{float(extremes['amplitude_conclusao_pp']):.2f}".replace(".", ",")
    amp_efic = f"{float(extremes['amplitude_eficiencia_pp']):.2f}".replace(".", ",")

    st.markdown(
        f"""
        <div class="pnp-story-box">
            <h4>Síntese Comparativa por Eixo (Região Geográfica — {period_label})</h4>
            <p>
                No recorte analisado (<b>{period_label}</b>), o eixo regional com <b>maior taxa de conclusão de ciclo</b> foi a região
                <b>{max_concl_reg} ({max_concl_val})</b>, enquanto a região com <b>menor taxa de conclusão de ciclo</b>
                foi o <b>{min_concl_reg} ({min_concl_val})</b> — uma diferença de <b>{amp_concl} pontos percentuais</b>.
            </p>
            <p style="margin-bottom:0;">
                Já no <b>Índice de Eficiência Acadêmica</b>, a região <b>{max_efic_reg}</b> também obteve o
                <b>maior índice ({max_efic_val})</b>, ao passo que a região <b>{min_efic_reg}</b> registrou o
                <b>menor índice ({min_efic_val})</b> (amplitude de <b>{amp_efic} p.p.</b>). Esse contraste ocorre porque,
                embora o {min_concl_reg} apresente maior retenção no período ({min_concl_ret} em curso retido),
                o {min_efic_reg} concentra uma evasão proporcionalmente mais elevada ({min_efic_evasao}), penalizando
                sua eficiência acadêmica final.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
