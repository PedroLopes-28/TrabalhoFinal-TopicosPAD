"""Testes unitários para o pré-processamento dos dados da PNP."""

from __future__ import annotations

import pandas as pd

from src.data.preprocessing import build_cycle_summary, clean_situacao_matricula


def _sample_raw_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Ano": 2024,
                "Região": " Sul ",
                "UF": "RS",
                "Estado": "Rio Grande do Sul",
                "Organização Acadêmica PNP": "Instituto Federal",
                "Instituicao": "IFRS",
                "Instituição (Nome)": "Instituto Federal do Rio Grande do Sul",
                "nomeUnidadeRecente": "Campus Porto Alegre",
                "categoriaSituacao": "Concluintes",
                "nomeSituacao": "Concluída",
                "FluxoRetido": "Em fluxo",
                "Número de Matrículas": 100,
            },
            {
                "Ano": 2024,
                "Região": "Sul",
                "UF": "RS",
                "Estado": "Rio Grande do Sul",
                "Organização Acadêmica PNP": "Instituto Federal",
                "Instituicao": "IFRS",
                "Instituição (Nome)": "Instituto Federal do Rio Grande do Sul",
                "nomeUnidadeRecente": "Campus Porto Alegre",
                "categoriaSituacao": "Evadidos",
                "nomeSituacao": "Abandono",
                "FluxoRetido": "Em fluxo",
                "Número de Matrículas": 50,
            },
            {
                "Ano": 2024,
                "Região": "Sul",
                "UF": "RS",
                "Estado": "Rio Grande do Sul",
                "Organização Acadêmica PNP": "Instituto Federal",
                "Instituicao": "IFRS",
                "Instituição (Nome)": "Instituto Federal do Rio Grande do Sul",
                "nomeUnidadeRecente": "Campus Porto Alegre",
                "categoriaSituacao": "Em curso",
                "nomeSituacao": "Em curso",
                "FluxoRetido": "Retido",
                "Número de Matrículas": 50,
            },
            {
                "Ano": 2024,
                "Região": "Sul",
                "UF": "RS",
                "Estado": "Rio Grande do Sul",
                "Organização Acadêmica PNP": "Instituto Federal",
                "Instituicao": "IFRS",
                "Instituição (Nome)": "Instituto Federal do Rio Grande do Sul",
                "nomeUnidadeRecente": "Campus Porto Alegre",
                "categoriaSituacao": "Em curso",
                "nomeSituacao": "Em curso",
                "FluxoRetido": "Em fluxo",
                "Número de Matrículas": 300,
            },
        ]
    )


def test_clean_situacao_matricula_strips_strings_and_types():
    cleaned = clean_situacao_matricula(_sample_raw_df())
    assert cleaned["Região"].iloc[0] == "Sul"
    assert cleaned["Ano"].dtype.kind in ("i", "u")


def test_build_cycle_summary_aggregates_buckets():
    summary = build_cycle_summary(_sample_raw_df())
    assert len(summary) == 1
    row = summary.iloc[0]
    assert row["concluintes"] == 100
    assert row["evadidos"] == 50
    assert row["retidos"] == 50
    assert row["em_curso_fluxo"] == 300
    assert row["base_ciclo"] == 200
    assert row["nao_concluintes"] == 100
    assert row["total_matriculas"] == 500
