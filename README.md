# PNP Analytics — Eficiência Acadêmica e Evasão de Ciclo

Painel analítico desenvolvido em **Python + Streamlit + Plotly** a partir dos microdados oficiais da **Plataforma Nilo Peçanha (PNP)** (`data/raw/`), com foco na aba **Indicadores Acadêmicos → Eficiência Acadêmica**.

## Estrutura do Projeto

```text
├── app.py                      # Aplicação principal Streamlit
├── requirements.txt            # Dependências Python
├── README.md                   # Documentação do projeto
├── .gitignore
├── data/
│   ├── raw/                    # CSVs originais da PNP
│   └── processed/              # Base agregada pronta para visualização
├── scripts/
│   └── prepare_data.py         # Pipeline ETL (raw -> processed)
├── src/
│   ├── data/
│   │   ├── loader.py           # Leitura dos dados brutos e processados
│   │   └── preprocessing.py    # Limpeza e agregação de ciclos
│   ├── analytics/
│   │   ├── indicators.py       # Fórmulas de ciclo e eficiência acadêmica
│   │   └── statistics.py       # Formatação padronizada e síntese de extremos
│   ├── visualization/
│   │   ├── theme.py            # Paleta inspirada na PNP e tema Plotly
│   │   ├── cards.py            # Cartões de KPI unificados (Gestalt)
│   │   ├── historical.py       # Série histórica em linhas (Conclusão vs. Não Conclusão)
│   │   ├── ranking.py          # Top 5 Melhor vs. Top 5 Pior conclusão
│   │   └── composition.py      # Conclusão e Eficiência Acadêmica por Região
│   └── storytelling/
│       └── annotations.py      # Metodologia, perguntas guiadas, slots de filtros e narrativa
├── assets/
│   └── styles.css              # Estilização institucional
├── .streamlit/
│   └── config.toml             # Tema do Streamlit
└── tests/
    ├── test_preprocessing.py   # Testes unitários do ETL
    └── test_indicators.py      # Testes unitários dos indicadores e extremos
```

## Melhorias em Relação à Solução Original (Power BI)

1. **Gestalt (Proximidade, Região Comum e Similaridade):** Todos os cartões de KPI estão agrupados em uma única faixa visual harmônica no topo (`#EDF5FF`), eliminando o cartão isolado em cinza que quebrava a unidade lógica no painel original.
2. **Consistência de Precisão Numérica:** Todos os percentuais são exibidos com exatamente duas casas decimais (`0,00%`), evitando divergências de arredondamento entre cartões, gráficos e textos.
3. **Série Temporal em Linhas + Referências:** A trajetória de 2017–2025 utiliza gráfico de linhas (ideal para tendência e velocidade de variação) com linhas pontilhadas de média histórica e média nacional nos comparativos.
4. **Transparência Metodológica:** Um painel retrátil explicita todas as fórmulas utilizadas (`Base do Ciclo`, `Conclusão`, `Evasão`, `Retenção`, `Não Conclusão` e `Índice de Eficiência Acadêmica`).
5. **Storytelling Contextual:** Inclui destaque para a oscilação pandêmica de 2021–2022 (COVID-19), perguntas norteadoras para gestores e síntese automática dos extremos regionais.
6. **Espaços Reservados para Filtros Sincronizados:** Áreas preparadas no layout e na assinatura das funções para futuros filtros de **alcance de anos** e **escolha de instituições**, garantindo sincronia entre visualizações.

## Como Executar

```bash
pip install -r requirements.txt
python scripts/prepare_data.py
streamlit run app.py
```

## Testes

```bash
pytest -v
```
