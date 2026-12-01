"""Cálculo dos indicadores acadêmicos de ciclo e eficiência da PNP."""

from __future__ import annotations

from typing import Iterable
import numpy as np
import pandas as pd

COUNT_COLUMNS = ["concluintes", "evadidos", "retidos", "nao_concluintes", "base_ciclo"]


def filter_by_years(
    df: pd.DataFrame,
    year_range: tuple[int, int] | None = None,
    n_years: int | None = None,
) -> pd.DataFrame:
    """Filtra o DataFrame por intervalo explícito de anos ou pelos últimos N anos."""
    if df.empty:
        return df.copy()

    if year_range is not None:
        start_year, end_year = year_range
        return df[(df["Ano"] >= start_year) & (df["Ano"] <= end_year)].copy()

    if n_years is not None:
        max_year = int(df["Ano"].max())
        min_year = max_year - n_years + 1
        return df[df["Ano"] >= min_year].copy()

    return df.copy()


def compute_cycle_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula taxas percentuais de ciclo e o Índice de Eficiência Acadêmica."""
    result = df.copy()

    if "base_ciclo" not in result.columns:
        result["base_ciclo"] = (
            result["concluintes"] + result["evadidos"] + result["retidos"]
        )
    if "nao_concluintes" not in result.columns:
        result["nao_concluintes"] = result["evadidos"] + result["retidos"]

    base = result["base_ciclo"].to_numpy(dtype=float)
    concl = result["concluintes"].to_numpy(dtype=float)
    evad = result["evadidos"].to_numpy(dtype=float)
    ret = result["retidos"].to_numpy(dtype=float)
    nao_concl = result["nao_concluintes"].to_numpy(dtype=float)
    denom_efic = concl + evad

    def _safe_pct(numerator: np.ndarray, denominator: np.ndarray) -> np.ndarray:
        out = np.zeros_like(numerator, dtype=float)
        return np.divide(100.0 * numerator, denominator, out=out, where=denominator > 0)

    result["conclusao_ciclo_pct"] = _safe_pct(concl, base)
    result["evasao_ciclo_pct"] = _safe_pct(evad, base)
    result["retencao_ciclo_pct"] = _safe_pct(ret, base)
    result["nao_conclusao_pct"] = _safe_pct(nao_concl, base)
    result["eficiencia_academica_pct"] = _safe_pct(concl, denom_efic)
    return result


def get_overall_last_n_years_kpis(
    df: pd.DataFrame,
    n_years: int = 5,
    year_range: tuple[int, int] | None = None,
) -> dict[str, float | int]:
    """Retorna os KPIs consolidados dos últimos N anos (ou do intervalo selecionado)."""
    scoped = filter_by_years(df, year_range=year_range, n_years=n_years)
    if scoped.empty:
        return {
            "start_year": 0,
            "end_year": 0,
            "concluintes": 0,
            "evadidos": 0,
            "retidos": 0,
            "nao_concluintes": 0,
            "base_ciclo": 0,
            "evasao_ciclo_pct": 0.0,
            "conclusao_ciclo_pct": 0.0,
            "retencao_ciclo_pct": 0.0,
            "nao_conclusao_pct": 0.0,
            "eficiencia_academica_pct": 0.0,
        }

    totals = scoped[COUNT_COLUMNS].sum().to_frame().T
    totals = compute_cycle_rates(totals).iloc[0]

    return {
        "start_year": int(scoped["Ano"].min()),
        "end_year": int(scoped["Ano"].max()),
        "concluintes": int(totals["concluintes"]),
        "evadidos": int(totals["evadidos"]),
        "retidos": int(totals["retidos"]),
        "nao_concluintes": int(totals["nao_concluintes"]),
        "base_ciclo": int(totals["base_ciclo"]),
        "evasao_ciclo_pct": float(totals["evasao_ciclo_pct"]),
        "conclusao_ciclo_pct": float(totals["conclusao_ciclo_pct"]),
        "retencao_ciclo_pct": float(totals["retencao_ciclo_pct"]),
        "nao_conclusao_pct": float(totals["nao_conclusao_pct"]),
        "eficiencia_academica_pct": float(totals["eficiencia_academica_pct"]),
    }


def get_historical_completion_series(
    df: pd.DataFrame,
    year_range: tuple[int, int] | None = None,
) -> pd.DataFrame:
    """Agrega a série histórica anual de conclusão vs. não conclusão de ciclos."""
    scoped = filter_by_years(df, year_range=year_range)
    yearly = (
        scoped.groupby("Ano", as_index=False)[COUNT_COLUMNS]
        .sum()
        .sort_values("Ano")
        .reset_index(drop=True)
    )
    return compute_cycle_rates(yearly)


def get_institution_ranking(
    df: pd.DataFrame,
    top_n: int = 5,
    n_years: int | None = 5,
    year_range: tuple[int, int] | None = None,
    institutions: Iterable[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, float]:
    """Retorna (top_best, top_worst, media_nacional) por Taxa de Conclusão de Ciclo.

    Mantém o parâmetro `institutions` pronto para o filtro futuro de faculdades.
    """
    scoped = filter_by_years(df, year_range=year_range, n_years=n_years)

    all_totals = compute_cycle_rates(scoped[COUNT_COLUMNS].sum().to_frame().T)
    national_avg = float(all_totals["conclusao_ciclo_pct"].iloc[0]) if not all_totals.empty else 0.0

    if institutions is not None:
        inst_list = list(institutions)
        if inst_list:
            scoped = scoped[scoped["Instituicao"].isin(inst_list)]

    grouped = (
        scoped.groupby(["Instituicao", "Instituição (Nome)", "Região"], as_index=False)[
            COUNT_COLUMNS
        ]
        .sum()
    )
    grouped = grouped[grouped["base_ciclo"] > 0].copy()
    grouped = compute_cycle_rates(grouped)

    top_best = (
        grouped.sort_values(
            ["conclusao_ciclo_pct", "base_ciclo"], ascending=[False, False]
        )
        .head(top_n)
        .reset_index(drop=True)
    )
    top_worst = (
        grouped.sort_values(
            ["conclusao_ciclo_pct", "base_ciclo"], ascending=[True, False]
        )
        .head(top_n)
        .reset_index(drop=True)
    )
    return top_best, top_worst, national_avg


def get_regional_indicators(
    df: pd.DataFrame,
    n_years: int = 5,
    year_range: tuple[int, int] | None = None,
) -> tuple[pd.DataFrame, float, float]:
    """Calcula Taxa de Conclusão de Ciclo e Eficiência Acadêmica por Região (eixo)."""
    scoped = filter_by_years(df, year_range=year_range, n_years=n_years)
    regional = scoped.groupby("Região", as_index=False)[COUNT_COLUMNS].sum()
    regional = compute_cycle_rates(regional)
    regional = regional.sort_values("conclusao_ciclo_pct", ascending=False).reset_index(
        drop=True
    )

    national = compute_cycle_rates(scoped[COUNT_COLUMNS].sum().to_frame().T)
    nat_conclusao = float(national["conclusao_ciclo_pct"].iloc[0]) if not national.empty else 0.0
    nat_eficiencia = float(national["eficiencia_academica_pct"].iloc[0]) if not national.empty else 0.0

    return regional, nat_conclusao, nat_eficiencia
