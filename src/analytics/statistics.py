"""Funções de formatação padronizada e síntese estatística para storytelling."""

from __future__ import annotations

import pandas as pd

# Precisão padronizada em todo o painel (corrige inconsistência de arredondamento da solução original)
PCT_DECIMALS = 2


def format_pct(value: float, decimals: int = PCT_DECIMALS) -> str:
    """Formata percentuais no padrão brasileiro com precisão consistente (ex.: 22,27%)."""
    formatted = f"{value:.{decimals}f}".replace(".", ",")
    return f"{formatted}%"


def format_int(value: int | float) -> str:
    """Formata inteiros com separador de milhar brasileiro (ex.: 1.457.701)."""
    return f"{int(round(value)):,}".replace(",", ".")


def summarize_regional_extremes(regional_df: pd.DataFrame) -> dict[str, str | float]:
    """Identifica as regiões com maior e menor conclusão de ciclo e eficiência acadêmica."""
    if regional_df.empty:
        return {}

    idx_max_concl = regional_df["conclusao_ciclo_pct"].idxmax()
    idx_min_concl = regional_df["conclusao_ciclo_pct"].idxmin()
    idx_max_efic = regional_df["eficiencia_academica_pct"].idxmax()
    idx_min_efic = regional_df["eficiencia_academica_pct"].idxmin()

    max_concl_row = regional_df.loc[idx_max_concl]
    min_concl_row = regional_df.loc[idx_min_concl]
    max_efic_row = regional_df.loc[idx_max_efic]
    min_efic_row = regional_df.loc[idx_min_efic]

    return {
        "max_conclusao_regiao": str(max_concl_row["Região"]),
        "max_conclusao_pct": float(max_concl_row["conclusao_ciclo_pct"]),
        "min_conclusao_regiao": str(min_concl_row["Região"]),
        "min_conclusao_pct": float(min_concl_row["conclusao_ciclo_pct"]),
        "min_conclusao_retencao_pct": float(min_concl_row["retencao_ciclo_pct"]),
        "min_conclusao_evasao_pct": float(min_concl_row["evasao_ciclo_pct"]),
        "max_eficiencia_regiao": str(max_efic_row["Região"]),
        "max_eficiencia_pct": float(max_efic_row["eficiencia_academica_pct"]),
        "min_eficiencia_regiao": str(min_efic_row["Região"]),
        "min_eficiencia_pct": float(min_efic_row["eficiencia_academica_pct"]),
        "min_eficiencia_evasao_pct": float(min_efic_row["evasao_ciclo_pct"]),
        "amplitude_conclusao_pp": float(
            max_concl_row["conclusao_ciclo_pct"] - min_concl_row["conclusao_ciclo_pct"]
        ),
        "amplitude_eficiencia_pp": float(
            max_efic_row["eficiencia_academica_pct"] - min_efic_row["eficiencia_academica_pct"]
        ),
    }
