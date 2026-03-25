# src/data/collectors/ons.py
"""
Coletor de dados abertos do ONS via AWS S3.

Todos os arquivos têm URLs determinísticas — não há scraping de HTML.
Cada método público monta a URL a partir de Config, baixa o CSV e
retorna DataFrame com tipos corretos.
"""
from __future__ import annotations

import io
from typing import Optional

import pandas as pd
import requests

from src.config.settings import Config
from src.data.collectors.base import BaseCollector
from src.utils.logger import logger


class ONSCollector(BaseCollector):
    """
    Acesso aos 7 datasets prioritários do portal dados.ons.org.br.

    Uso:
        collector = ONSCollector()
        df = collector.carga_diaria(2025)
        df = collector.geracao_usina(2025, month=3)
    """

    def __init__(self, timeout: int = Config.ONS_TIMEOUT) -> None:
        self._session = requests.Session()
        self._timeout = timeout

    @property
    def source_name(self) -> str:
        return "ONS"

    def health_check(self) -> bool:
        """Verifica acesso ao S3 do ONS baixando o menor arquivo disponível."""
        try:
            url = self._build_url("capacidade_geracao")
            resp = self._session.head(url, timeout=self._timeout)
            return resp.status_code == 200
        except requests.RequestException:
            return False

    # ------------------------------------------------------------------
    # Datasets públicos
    # ------------------------------------------------------------------

    def carga_diaria(self, year: int) -> pd.DataFrame:
        """
        Carga de energia diária por subsistema (MWmed).

        Colunas: id_subsistema, nom_subsistema, din_instante,
                 val_cargaenergiamwmed
        Disponível: 2000–presente | Atualização: diária 12h e 19h
        """
        df = self._download(self._build_url("carga_diaria", year=year))
        df["din_instante"] = pd.to_datetime(df["din_instante"])
        logger.info(f"[ONS] carga_diaria {year}: {len(df)} registros")
        return df

    def ear_subsistema(self, year: int) -> pd.DataFrame:
        """
        Energia Armazenada nos Reservatórios por subsistema (MWmês e %).

        Principal indicador de pressão sobre o PLD: quando EAR cai, PLD sobe.
        Colunas: id_subsistema, nom_subsistema, ear_data,
                 ear_max_subsistema, ear_verif_subsistema_mwmes,
                 ear_verif_subsistema_percentual
        Disponível: 2000–presente
        """
        df = self._download(self._build_url("ear_subsistema", year=year))
        df["ear_data"] = pd.to_datetime(df["ear_data"])
        logger.info(f"[ONS] ear_subsistema {year}: {len(df)} registros")
        return df

    def ear_reservatorio(self, year: int) -> pd.DataFrame:
        """
        Energia Armazenada por reservatório individual (MWmês e %).

        Granularidade maior que ear_subsistema — útil para análise de
        usinas específicas (Itaipu, Tucuruí, Serra da Mesa, etc.)
        Disponível: 2000–presente
        """
        df = self._download(self._build_url("ear_reservatorio", year=year))
        for col in ("ear_data", "din_instante", "dat_referencia"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col])
                break
        logger.info(f"[ONS] ear_reservatorio {year}: {len(df)} registros")
        return df

    def geracao_usina(self, year: int, month: Optional[int] = None) -> pd.DataFrame:
        """
        Geração verificada por usina em base horária (MWmed).

        A partir de 2022 o ONS publica arquivos mensais — `month` é
        obrigatório para anos >= Config.ONS_GERACAO_MONTHLY_SINCE.

        Atenção: arquivos grandes (~66 MB/mês em CSV). Para processar
        múltiplos meses, prefira o formato Parquet (4–5x menor).

        Disponível: 2000–presente
        """
        if year >= Config.ONS_GERACAO_MONTHLY_SINCE:
            if month is None:
                raise ValueError(
                    f"'month' é obrigatório para anos >= "
                    f"{Config.ONS_GERACAO_MONTHLY_SINCE}. "
                    f"Exemplo: geracao_usina({year}, month=1)"
                )
            url = self._build_url("geracao_usina_mensal", year=year, month=month)
            label = f"{year}-{month:02d}"
        else:
            url = self._build_url("geracao_usina_anual", year=year)
            label = str(year)

        df = self._download(url)
        for col in ("din_instante", "dat_referencia"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col])
                break
        logger.info(f"[ONS] geracao_usina {label}: {len(df)} registros")
        return df

    def cmo_semanal(self, year: int) -> pd.DataFrame:
        """
        Custo Marginal de Operação semanal por submercado e patamar (R$/MWh).

        Proxy do PLD com correlação histórica >95% — recomendado para o
        MVP enquanto o acesso direto à CCEE não é implementado.
        Colunas: id_subsistema, nom_subsistema, din_instante,
                 val_cmomediasemanal, val_cmoleve, val_cmomedia, val_cmopesada
        Disponível: 2005–presente
        """
        df = self._download(self._build_url("cmo_semanal", year=year))
        df["din_instante"] = pd.to_datetime(df["din_instante"])
        logger.info(f"[ONS] cmo_semanal {year}: {len(df)} registros")
        return df

    def capacidade_geracao(self) -> pd.DataFrame:
        """
        Capacidade instalada atual de todas as usinas despachadas pelo ONS (MW).

        Snapshot sem histórico — retorna sempre o estado mais recente.
        Colunas: id_subsistema, nom_usina, nom_tipousina,
                 nom_combustivel, val_potenciaefetiva, ...
        """
        df = self._download(self._build_url("capacidade_geracao"))
        for col in ("dat_entradaoperacao", "dat_entradateste", "dat_desativacao"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        logger.info(f"[ONS] capacidade_geracao: {len(df)} usinas")
        return df

    def intercambio_nacional(self, year: int) -> pd.DataFrame:
        """
        Intercâmbio de energia entre subsistemas em base horária (MWmed).

        Disponível: 2000–presente
        """
        df = self._download(self._build_url("intercambio_nacional", year=year))
        for col in ("din_instante", "dat_referencia"):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col])
                break
        logger.info(f"[ONS] intercambio_nacional {year}: {len(df)} registros")
        return df

    # ------------------------------------------------------------------
    # Interno
    # ------------------------------------------------------------------

    def _build_url(
        self,
        dataset: str,
        year: Optional[int] = None,
        month: Optional[int] = None,
    ) -> str:
        """Monta a URL S3 a partir dos metadados em Config.ONS_DATASETS."""
        meta = Config.ONS_DATASETS[dataset]
        pattern = meta["pattern"]
        slug = meta["slug"]
        filename = pattern.format(year=year, month=month) if year else pattern
        return f"{Config.ONS_BASE_URL}/{slug}/{filename}"

    def _download(self, url: str) -> pd.DataFrame:
        """Baixa CSV do S3 e retorna DataFrame bruto (sem parse de datas)."""
        logger.debug(f"[ONS] GET {url}")
        response = self._session.get(url, timeout=self._timeout)
        response.raise_for_status()
        return pd.read_csv(
            io.StringIO(response.text),
            sep=Config.CSV_SEP,
            decimal=Config.CSV_DECIMAL,
            encoding=Config.CSV_ENCODING,
        )
