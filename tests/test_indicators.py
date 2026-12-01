"""Testes unitários para cálculos de indicadores e estatísticas."""

from __future__ import annotations

import pandas as pd
import pytest

from src.analytics.indicators import (
    compute_cycle_rates,
    get_historical_completion_series,
    get_institution_ranking,
    get_overall_last_n_years_kpis,
    get_regional_indicators,
)
from src.analytics.statistics import format_int, format_pct, summarize_regional_extremes


def _sample_cycles_df() -> pd.DataFrame:
    rows = [
        # 2020 (fora dos últimos 5 anos quando max=2025)
        {
            "Ano": 2020,
            "Região": "Sul",
            "UF": "RS",
            "Estado": "Rio Grande do Sul",
            "Organização Acadêmica PNP": "Instituto Federal",
            "Instituicao": "INST_A",
            "Instituição (Nome)": "Instituição A",
            "concluintes": 40,
            "evadidos": 40,
            "retidos": 20,
            "em_curso_fluxo": 50,
            "base_ciclo": 100,
            "nao_concluintes": 60,
        },
        # 2021..2025
        {
            "Ano": 2021,
            "Região": "Sul",
            "UF": "RS",
            "Estado": "Rio Grande do Sul",
            "Organização Acadêmica PNP": "Instituto Federal",
            "Instituicao": "INST_A",
            "Instituição (Nome)": "Instituição A",
            "concluintes": 80,
            "evadidos": 10,
            "retidos": 10,
            "em_curso_fluxo": 50,
            "base_ciclo": 100,
            "nao_concluintes": 20,
        },
        {
            "Ano": 2025,
            "Região": "Nordeste",
            "UF": "PE",
            "Estado": "Pernambuco",
            "Organização Acadêmica PNP": "Instituto Federal",
            "Instituicao": "INST_B",
            "Instituição (Nome)": "Instituição B",
            "concluintes": 20,
            "evadidos": 50,
            "retidos": 30,
            "em_curso_fluxo": 40,
            "base_ciclo": 100,
            "nao_concluintes": 80,
        },
    ]
    return pd.DataFrame(rows)


def test_compute_cycle_rates_and_zero_division():
    df = pd.DataFrame(
        [
            {"concluintes": 60, "evadidos": 20, "retidos": 20},
            {"concluintes": 0, "evadidos": 0, "retidos": 0},
        ]
    )
    res = compute_cycle_rates(df)
    assert res.loc[0, "conclusao_ciclo_pct"] == pytest.approx(60.0)
    assert res.loc[0, "evasao_ciclo_pct"] == pytest.approx(20.0)
    assert res.loc[0, "retencao_ciclo_pct"] == pytest.approx(20.0)
    assert res.loc[0, "nao_conclusao_pct"] == pytest.approx(40.0)
    assert res.loc[0, "eficiencia_academica_pct"] == pytest.approx(75.0)
    assert res.loc[1, "conclusao_ciclo_pct"] == 0.0
    assert res.loc[1, "eficiencia_academica_pct"] == 0.0


def test_last_5_years_kpis_excludes_older_years():
    df = _sample_cycles_df()
    kpis = get_overall_last_n_years_kpis(df, n_years=5)
    # 2021..2025 -> concluintes=100, evadidos=60, retidos=40, base=200
    assert kpis["start_year"] == 2021
    assert kpis["end_year"] == 2025
    assert kpis["evasao_ciclo_pct"] == pytest.approx(30.0)
    assert kpis["conclusao_ciclo_pct"] == pytest.approx(50.0)
    assert kpis["nao_conclusao_pct"] == pytest.approx(50.0)


def test_historical_series_complements_to_100():
    df = _sample_cycles_df()
    series = get_historical_completion_series(df)
    assert len(series) == 3
    sums = series["conclusao_ciclo_pct"] + series["nao_conclusao_pct"]
    assert all(pytest.approx(100.0) == val for val in sums)


def test_institution_ranking_and_regional_extremes():
    df = _sample_cycles_df()
    best, worst, nat_avg = get_institution_ranking(df, top_n=1, n_years=5)
    assert best.iloc[0]["Instituicao"] == "INST_A"
    assert worst.iloc[0]["Instituicao"] == "INST_B"
    assert nat_avg == pytest.approx(50.0)

    regional_df, _, _ = get_regional_indicators(df, n_years=5)
    extremes = summarize_regional_extremes(regional_df)
    assert extremes["max_conclusao_regiao"] == "Sul"
    assert extremes["min_conclusao_regiao"] == "Nordeste"
    assert extremes["max_eficiencia_regiao"] == "Sul"
    assert extremes["min_eficiencia_regiao"] == "Nordeste"


def test_formatting_helpers():
    assert format_pct(22.266) == "22,27%"
    assert format_int(1457701) == "1.457.701"
