"""
Exceções personalizadas da aplicação Análise de Ações – Método Barsi.

Pensado para Python 3.12.10.
"""

from __future__ import annotations


class AppError(Exception):
    """Erro base da aplicação."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class DataFetchError(AppError):
    """Erro ao buscar dados externos (web, arquivos etc.)."""


class DataPreprocessingError(AppError):
    """Erro durante a limpeza e transformação dos dados."""


class ScoringError(AppError):
    """Erro durante o cálculo de scores e indicadores."""


class FilterError(AppError):
    """Erro durante a aplicação de filtros aos dados."""


class SimulationError(AppError):
    """Erro durante a simulação de aportes e dividendos."""
