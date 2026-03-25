# src/data/collectors/base.py
"""
Contrato base para todos os coletores de dados.

Por que uma ABC aqui?
Futuros coletores (CCEECollector, ANEELCollector) terão estratégias de
download diferentes — CSV direto vs. Playwright vs. API autenticada.
A ABC garante que código de alto nível dependa do contrato, não da
implementação (DIP), e que novos coletores não exijam modificar os
existentes (OCP).
"""
from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class BaseCollector(ABC):
    """
    Interface comum a todos os coletores de dados do mercado elétrico.

    Subclasses devem implementar:
        source_name  — identificador legível da fonte (ex: "ONS", "CCEE")
        health_check — verifica se a fonte está acessível
        _download    — baixa uma URL e retorna DataFrame bruto
    """

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Nome legível da fonte de dados (ex: 'ONS', 'CCEE')."""
        ...

    @abstractmethod
    def health_check(self) -> bool:
        """
        Verifica se a fonte de dados está acessível.

        Returns:
            True se a fonte respondeu com sucesso, False caso contrário.
        """
        ...

    @abstractmethod
    def _download(self, url: str) -> pd.DataFrame:
        """
        Baixa o conteúdo de uma URL e retorna DataFrame bruto.

        Cada subclasse implementa sua própria estratégia:
        ONSCollector usa requests direto ao S3;
        CCEECollector usará Playwright para contornar WAF.

        Args:
            url: URL completa do recurso a baixar.

        Returns:
            DataFrame com os dados crus — sem parse de datas ou validação.

        Raises:
            requests.HTTPError: Se a resposta for 4xx ou 5xx.
        """
        ...
