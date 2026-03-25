# tests/data/collectors/test_ons_collector.py
"""
Testes unitários do ONSCollector.

Nenhum teste bate na rede real — todas as chamadas HTTP são interceptadas
pela biblioteca `responses`. Isso garante velocidade e isolamento.
"""
import io

import pandas as pd
import pytest
import responses as resp
from requests import HTTPError

from src.config.settings import Config
from src.data.collectors.base import BaseCollector
from src.data.collectors.ons import ONSCollector


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _csv(rows: list[str]) -> str:
    """Monta CSV no formato ONS: separador ';', decimal '.'"""
    return "\n".join(rows)


CARGA_CSV = _csv([
    "id_subsistema;nom_subsistema;din_instante;val_cargaenergiamwmed",
    "SE;Sudeste;2025-01-01;35000.5",
    "NE;Nordeste;2025-01-01;12000.0",
])

EAR_CSV = _csv([
    "id_subsistema;nom_subsistema;ear_data;ear_max_subsistema;ear_verif_subsistema_mwmes;ear_verif_subsistema_percentual",
    "SE;SUDESTE;2025-01-01;204615.0;105000.0;51.3",
])

CMO_CSV = _csv([
    "id_subsistema;nom_subsistema;din_instante;val_cmomediasemanal;val_cmoleve;val_cmomedia;val_cmopesada",
    "SE;SUDESTE;2025-01-03;120.5;110.0;120.5;135.0",
])

CAPACIDADE_CSV = _csv([
    "id_subsistema;nom_subsistema;nom_usina;nom_tipousina;nom_combustivel;val_potenciaefetiva;dat_entradaoperacao;dat_desativacao",
    "SE;SUDESTE;ITAIPU;HIDROELÉTRICA;HIDRÁULICA;700.0;1984-05-05;",
])

INTERCAMBIO_CSV = _csv([
    "din_instante;id_subsistema_de;id_subsistema_para;val_intercambiomwmed",
    "2025-01-01 01:00:00;SE;NE;1500.0",
])

GERACAO_CSV = _csv([
    "id_usina;nom_usina;din_instante;val_geracao",
    "1;ITAIPU;2025-01-01 00:00:00;14000.0",
])


# ---------------------------------------------------------------------------
# 1. Herança e contrato ABC
# ---------------------------------------------------------------------------

class TestBaseCollectorContract:
    def test_ons_collector_is_base_collector(self):
        assert issubclass(ONSCollector, BaseCollector)

    def test_source_name(self):
        assert ONSCollector().source_name == "ONS"

    def test_cannot_instantiate_base_collector(self):
        with pytest.raises(TypeError):
            BaseCollector()


# ---------------------------------------------------------------------------
# 2. Construção de URLs
# ---------------------------------------------------------------------------

class TestBuildUrl:
    def test_carga_diaria_url(self):
        url = ONSCollector()._build_url("carga_diaria", year=2025)
        assert "carga_energia_di" in url
        assert "CARGA_ENERGIA_2025.csv" in url
        assert url.startswith(Config.ONS_BASE_URL)

    def test_ear_subsistema_url(self):
        url = ONSCollector()._build_url("ear_subsistema", year=2024)
        assert "EAR_DIARIO_SUBSISTEMA_2024.csv" in url

    def test_cmo_semanal_url(self):
        url = ONSCollector()._build_url("cmo_semanal", year=2023)
        assert "CMO_SEMANAL_2023.csv" in url

    def test_capacidade_geracao_url_has_no_year(self):
        url = ONSCollector()._build_url("capacidade_geracao")
        assert "CAPACIDADE_GERACAO.csv" in url
        assert "{year}" not in url

    def test_geracao_usina_anual_url(self):
        url = ONSCollector()._build_url("geracao_usina_anual", year=2021)
        assert "GERACAO_USINA-2_2021.csv" in url

    def test_geracao_usina_mensal_url(self):
        url = ONSCollector()._build_url("geracao_usina_mensal", year=2025, month=3)
        assert "GERACAO_USINA-2_2025_03.csv" in url

    def test_intercambio_nacional_url(self):
        url = ONSCollector()._build_url("intercambio_nacional", year=2025)
        assert "INTERCAMBIO_NACIONAL_2025.csv" in url


# ---------------------------------------------------------------------------
# 3. carga_diaria
# ---------------------------------------------------------------------------

class TestCargaDiaria:
    @resp.activate
    def test_returns_dataframe(self):
        url = ONSCollector()._build_url("carga_diaria", year=2025)
        resp.add(resp.GET, url, body=CARGA_CSV, status=200)
        df = ONSCollector().carga_diaria(2025)
        assert isinstance(df, pd.DataFrame)

    @resp.activate
    def test_date_column_is_datetime(self):
        url = ONSCollector()._build_url("carga_diaria", year=2025)
        resp.add(resp.GET, url, body=CARGA_CSV, status=200)
        df = ONSCollector().carga_diaria(2025)
        assert pd.api.types.is_datetime64_any_dtype(df["din_instante"])

    @resp.activate
    def test_row_count(self):
        url = ONSCollector()._build_url("carga_diaria", year=2025)
        resp.add(resp.GET, url, body=CARGA_CSV, status=200)
        df = ONSCollector().carga_diaria(2025)
        assert len(df) == 2

    @resp.activate
    def test_raises_on_404(self):
        url = ONSCollector()._build_url("carga_diaria", year=1900)
        resp.add(resp.GET, url, status=404)
        with pytest.raises(HTTPError):
            ONSCollector().carga_diaria(1900)


# ---------------------------------------------------------------------------
# 4. ear_subsistema
# ---------------------------------------------------------------------------

class TestEARSubsistema:
    @resp.activate
    def test_date_column_parsed(self):
        url = ONSCollector()._build_url("ear_subsistema", year=2025)
        resp.add(resp.GET, url, body=EAR_CSV, status=200)
        df = ONSCollector().ear_subsistema(2025)
        assert pd.api.types.is_datetime64_any_dtype(df["ear_data"])

    @resp.activate
    def test_percentual_column_is_float(self):
        url = ONSCollector()._build_url("ear_subsistema", year=2025)
        resp.add(resp.GET, url, body=EAR_CSV, status=200)
        df = ONSCollector().ear_subsistema(2025)
        assert df["ear_verif_subsistema_percentual"].dtype == float


# ---------------------------------------------------------------------------
# 5. geracao_usina — lógica anual vs. mensal
# ---------------------------------------------------------------------------

class TestGeracaoUsina:
    def test_raises_when_year_gte_2022_and_no_month(self):
        with pytest.raises(ValueError, match="month"):
            ONSCollector().geracao_usina(2022)

    def test_raises_when_year_gte_2022_and_no_month_current(self):
        with pytest.raises(ValueError, match="month"):
            ONSCollector().geracao_usina(2025)

    @resp.activate
    def test_annual_url_used_for_pre_2022(self):
        url = ONSCollector()._build_url("geracao_usina_anual", year=2021)
        resp.add(resp.GET, url, body=GERACAO_CSV, status=200)
        df = ONSCollector().geracao_usina(2021)
        assert isinstance(df, pd.DataFrame)

    @resp.activate
    def test_monthly_url_used_for_2022_onwards(self):
        url = ONSCollector()._build_url("geracao_usina_mensal", year=2025, month=1)
        resp.add(resp.GET, url, body=GERACAO_CSV, status=200)
        df = ONSCollector().geracao_usina(2025, month=1)
        assert isinstance(df, pd.DataFrame)

    @resp.activate
    def test_month_zero_padded_in_url(self):
        url = ONSCollector()._build_url("geracao_usina_mensal", year=2025, month=3)
        resp.add(resp.GET, url, body=GERACAO_CSV, status=200)
        ONSCollector().geracao_usina(2025, month=3)
        assert "2025_03" in resp.calls[0].request.url


# ---------------------------------------------------------------------------
# 6. cmo_semanal
# ---------------------------------------------------------------------------

class TestCMOSemanal:
    @resp.activate
    def test_returns_dataframe_with_cmo_columns(self):
        url = ONSCollector()._build_url("cmo_semanal", year=2025)
        resp.add(resp.GET, url, body=CMO_CSV, status=200)
        df = ONSCollector().cmo_semanal(2025)
        assert "val_cmomediasemanal" in df.columns
        assert "val_cmoleve" in df.columns

    @resp.activate
    def test_date_column_parsed(self):
        url = ONSCollector()._build_url("cmo_semanal", year=2025)
        resp.add(resp.GET, url, body=CMO_CSV, status=200)
        df = ONSCollector().cmo_semanal(2025)
        assert pd.api.types.is_datetime64_any_dtype(df["din_instante"])


# ---------------------------------------------------------------------------
# 7. capacidade_geracao
# ---------------------------------------------------------------------------

class TestCapacidadeGeracao:
    @resp.activate
    def test_returns_dataframe(self):
        url = ONSCollector()._build_url("capacidade_geracao")
        resp.add(resp.GET, url, body=CAPACIDADE_CSV, status=200)
        df = ONSCollector().capacidade_geracao()
        assert isinstance(df, pd.DataFrame)
        assert "nom_usina" in df.columns

    @resp.activate
    def test_date_columns_parsed(self):
        url = ONSCollector()._build_url("capacidade_geracao")
        resp.add(resp.GET, url, body=CAPACIDADE_CSV, status=200)
        df = ONSCollector().capacidade_geracao()
        assert pd.api.types.is_datetime64_any_dtype(df["dat_entradaoperacao"])


# ---------------------------------------------------------------------------
# 8. intercambio_nacional
# ---------------------------------------------------------------------------

class TestIntercambioNacional:
    @resp.activate
    def test_returns_dataframe_with_date(self):
        url = ONSCollector()._build_url("intercambio_nacional", year=2025)
        resp.add(resp.GET, url, body=INTERCAMBIO_CSV, status=200)
        df = ONSCollector().intercambio_nacional(2025)
        assert pd.api.types.is_datetime64_any_dtype(df["din_instante"])


# ---------------------------------------------------------------------------
# 9. health_check
# ---------------------------------------------------------------------------

class TestHealthCheck:
    @resp.activate
    def test_returns_true_when_reachable(self):
        url = ONSCollector()._build_url("capacidade_geracao")
        resp.add(resp.HEAD, url, status=200)
        assert ONSCollector().health_check() is True

    @resp.activate
    def test_returns_false_when_unreachable(self):
        url = ONSCollector()._build_url("capacidade_geracao")
        resp.add(resp.HEAD, url, status=503)
        assert ONSCollector().health_check() is False
