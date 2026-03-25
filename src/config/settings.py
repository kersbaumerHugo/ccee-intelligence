# src/config/settings.py
"""
Fonte única de verdade para todas as configurações do projeto.
"""
from types import MappingProxyType


class Config:
    # ------------------------------------------------------------------
    # ONS — Operador Nacional do Sistema Elétrico
    # ------------------------------------------------------------------
    ONS_BASE_URL: str = (
        "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"
    )
    ONS_TIMEOUT: int = 30  # segundos

    # A partir deste ano, geracao_usina publica arquivos mensais (não anuais)
    ONS_GERACAO_MONTHLY_SINCE: int = 2022

    # Ano mais antigo disponível nos datasets do ONS
    ONS_HISTORY_START: int = 2000

    # ------------------------------------------------------------------
    # Formato dos CSVs do ONS (consistente em todos os datasets)
    # ------------------------------------------------------------------
    CSV_SEP: str = ";"
    CSV_DECIMAL: str = "."
    CSV_ENCODING: str = "utf-8"

    # ------------------------------------------------------------------
    # Slugs e padrões de arquivo por dataset (OCP: adicionar aqui, não nos coletores)
    # ------------------------------------------------------------------
    ONS_DATASETS: MappingProxyType = MappingProxyType({
        "carga_diaria": {
            "slug": "carga_energia_di",
            "pattern": "CARGA_ENERGIA_{year}.csv",
            "date_col": "din_instante",
        },
        "ear_subsistema": {
            "slug": "ear_subsistema_di",
            "pattern": "EAR_DIARIO_SUBSISTEMA_{year}.csv",
            "date_col": "ear_data",
        },
        "ear_reservatorio": {
            "slug": "ear_reservatorio_di",
            "pattern": "EAR_DIARIO_RESERVATORIOS_{year}.csv",
            "date_col": "ear_data",
        },
        "cmo_semanal": {
            "slug": "cmo_se",
            "pattern": "CMO_SEMANAL_{year}.csv",
            "date_col": "din_instante",
        },
        "capacidade_geracao": {
            "slug": "capacidade-geracao",
            "pattern": "CAPACIDADE_GERACAO.csv",   # sem ano
            "date_col": None,
        },
        "intercambio_nacional": {
            "slug": "intercambio_nacional_ho",
            "pattern": "INTERCAMBIO_NACIONAL_{year}.csv",
            "date_col": "din_instante",
        },
        "geracao_usina_anual": {
            "slug": "geracao_usina_2_ho",
            "pattern": "GERACAO_USINA-2_{year}.csv",
            "date_col": "din_instante",
        },
        "geracao_usina_mensal": {
            "slug": "geracao_usina_2_ho",
            "pattern": "GERACAO_USINA-2_{year}_{month:02d}.csv",
            "date_col": "din_instante",
        },
    })
