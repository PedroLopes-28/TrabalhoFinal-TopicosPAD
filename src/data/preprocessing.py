"""Pré-processamento e padronização dos dados de situação de matrícula da PNP."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from src.data.loader import (
    PROCESSED_CYCLES_CSV,
    PROCESSED_CYCLES_PARQUET,
    PROCESSED_DIR,
    load_raw_situacao_matricula,
)

GROUP_COLUMNS = [
    "Ano",
    "Região",
    "UF",
    "Estado",
    "Organização Acadêmica PNP",
    "Instituicao",
    "Instituição (Nome)",
]


def clean_situacao_matricula(df: pd.DataFrame) -> pd.DataFrame:
    """Limpa colunas textuais, valida tipos numéricos e remove valores inválidos."""
    cleaned = df.copy()
    text_cols = [
        "Região",
        "UF",
        "Estado",
        "Organização Acadêmica PNP",
        "Instituicao",
        "Instituição (Nome)",
        "nomeUnidadeRecente",
        "categoriaSituacao",
        "nomeSituacao",
        "FluxoRetido",
    ]
    for col in text_cols:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip()

    cleaned["Ano"] = pd.to_numeric(cleaned["Ano"], errors="coerce").astype("Int64")
    cleaned["Número de Matrículas"] = (
        pd.to_numeric(cleaned["Número de Matrículas"], errors="coerce")
        .fillna(0)
        .astype(int)
    )
    cleaned = cleaned.dropna(subset=["Ano", "Região", "Instituicao"])
    cleaned = cleaned[cleaned["Número de Matrículas"] >= 0].copy()
    cleaned["Ano"] = cleaned["Ano"].astype(int)
    return cleaned


def build_cycle_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega matrículas por ano, região e instituição nas categorias de ciclo da PNP.

    Categorias derivadas:
    - concluintes: categoriaSituacao == 'Concluintes'
    - evadidos: categoriaSituacao == 'Evadidos'
    - retidos: categoriaSituacao == 'Em curso' e FluxoRetido == 'Retido'
    - em_curso_fluxo: categoriaSituacao == 'Em curso' e FluxoRetido == 'Em fluxo'
    - base_ciclo: concluintes + evadidos + retidos
    - nao_concluintes: evadidos + retidos
    """
    cleaned = clean_situacao_matricula(df)

    def _classify_bucket(row: pd.Series) -> str:
        cat = row["categoriaSituacao"]
        fluxo = row["FluxoRetido"]
        if cat == "Concluintes":
            return "concluintes"
        if cat == "Evadidos":
            return "evadidos"
        if cat == "Em curso" and fluxo == "Retido":
            return "retidos"
        return "em_curso_fluxo"

    cleaned["bucket"] = cleaned.apply(_classify_bucket, axis=1)

    pivoted = (
        cleaned.pivot_table(
            index=GROUP_COLUMNS,
            columns="bucket",
            values="Número de Matrículas",
            aggfunc="sum",
            fill_value=0,
        )
        .reset_index()
    )
    pivoted.columns.name = None

    for col in ("concluintes", "evadidos", "retidos", "em_curso_fluxo"):
        if col not in pivoted.columns:
            pivoted[col] = 0

    pivoted["base_ciclo"] = (
        pivoted["concluintes"] + pivoted["evadidos"] + pivoted["retidos"]
    )
    pivoted["nao_concluintes"] = pivoted["evadidos"] + pivoted["retidos"]
    pivoted["total_matriculas"] = pivoted["base_ciclo"] + pivoted["em_curso_fluxo"]

    return pivoted.sort_values(["Ano", "Região", "Instituicao"]).reset_index(drop=True)


def run_preprocessing(
    raw_dir: Path | str | None = None,
    processed_dir: Path | str | None = None,
) -> pd.DataFrame:
    """Executa o pipeline completo de preparação dos dados e salva em data/processed/."""
    raw_df = load_raw_situacao_matricula(raw_dir=raw_dir)
    summary_df = build_cycle_summary(raw_df)

    out_dir = Path(processed_dir) if processed_dir else PROCESSED_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    csv_path = out_dir / PROCESSED_CYCLES_CSV
    summary_df.to_csv(csv_path, index=False, encoding="utf-8")

    parquet_path = out_dir / PROCESSED_CYCLES_PARQUET
    try:
        summary_df.to_parquet(parquet_path, index=False)
    except ImportError:
        # Mantém CSV caso pyarrow/fastparquet não esteja instalado no ambiente
        pass

    return summary_df
