"""Script CLI para preparar os datasets processados a partir de data/raw/."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.preprocessing import run_preprocessing


def main() -> None:
    print("Iniciando pré-processamento dos dados da Plataforma Nilo Peçanha...")
    df = run_preprocessing()
    years = sorted(df["Ano"].unique().tolist())
    regions = sorted(df["Região"].unique().tolist())
    n_inst = df["Instituicao"].nunique()
    print(f"Registros agregados: {len(df)}")
    print(f"Anos disponíveis: {years[0]} a {years[-1]} ({len(years)} anos)")
    print(f"Regiões geográficas: {', '.join(regions)}")
    print(f"Instituições distintas: {n_inst}")
    print("Dados processados salvos em data/processed/ com sucesso.")


if __name__ == "__main__":
    main()
