"""Carregamento de dados brutos e processados da Plataforma Nilo Peçanha."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

SITUACAO_MATRICULA_FILE = "SituacaoMatricula.csv"
DADOS_GERAIS_FILE = "DadosGerais.csv"
CLASSIFICACAO_FILE = "CassificacaoRacialRendaSexo.csv"
PROCESSED_CYCLES_PARQUET = "cycles_summary.parquet"
PROCESSED_CYCLES_CSV = "cycles_summary.csv"


def load_raw_situacao_matricula(raw_dir: Path | str | None = None) -> pd.DataFrame:
    """Carrega o arquivo bruto SituacaoMatricula.csv com separador ';' e encoding UTF-8."""
    base_dir = Path(raw_dir) if raw_dir else RAW_DIR
    path = base_dir / SITUACAO_MATRICULA_FILE
    if not path.exists():
        raise FileNotFoundError(f"Arquivo bruto não encontrado: {path}")
    return pd.read_csv(path, sep=";", encoding="utf-8", low_memory=False)


def load_raw_dados_gerais(raw_dir: Path | str | None = None) -> pd.DataFrame:
    """Carrega o arquivo bruto DadosGerais.csv com separador ';' e decimais brasileiros."""
    base_dir = Path(raw_dir) if raw_dir else RAW_DIR
    path = base_dir / DADOS_GERAIS_FILE
    if not path.exists():
        raise FileNotFoundError(f"Arquivo bruto não encontrado: {path}")
    return pd.read_csv(path, sep=";", decimal=",", encoding="utf-8", low_memory=False)


def load_processed_cycles(processed_dir: Path | str | None = None) -> pd.DataFrame:
    """Carrega a tabela agregada de ciclos processada (Parquet preferencial, CSV fallback)."""
    base_dir = Path(processed_dir) if processed_dir else PROCESSED_DIR
    parquet_path = base_dir / PROCESSED_CYCLES_PARQUET
    csv_path = base_dir / PROCESSED_CYCLES_CSV

    if parquet_path.exists():
        try:
            return pd.read_parquet(parquet_path)
        except ImportError:
            if csv_path.exists():
                return pd.read_csv(csv_path, encoding="utf-8")
            raise
    if csv_path.exists():
        return pd.read_csv(csv_path, encoding="utf-8")

    raise FileNotFoundError(
        f"Dados processados não encontrados em {base_dir}. "
        "Execute 'python scripts/prepare_data.py' primeiro."
    )
