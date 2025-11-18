"""
Filtros puros para o Método Barsi.

Pensado para Python 3.12.10.

Inclui filtros por:
- Dividend Yield
- ROE
- ROIC
- Setor
- Dívida/Patrimônio
- Margem Líquida
- Preço máximo
- Liquidez mínima
- Barsi Score mínimo
"""

from __future__ import annotations

from typing import Iterable

import pandas as pd

from src.utils.exceptions import FilterError


def _ensure_column(df: pd.DataFrame, column: str) -> None:
    """Valida se a coluna existe no DataFrame."""
    if column not in df.columns:
        raise FilterError(f"Coluna obrigatória ausente: '{column}'")


def filtrar_por_dy(df: pd.DataFrame, minimo: float) -> pd.DataFrame:
    """
    Filtra ações pelo Dividend Yield mínimo.

    Parameters
    ----------
    df:
        DataFrame com coluna 'dy' (decimal).
    minimo:
        Valor mínimo de dy (decimal, ex.: 0.06 para 6%).

    Returns
    -------
    pandas.DataFrame
        DataFrame filtrado.
    """
    _ensure_column(df, "dy")
    if minimo < 0:
        raise FilterError("Valor mínimo de dy não pode ser negativo.")

    mask = df["dy"].fillna(0) >= minimo
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_roe(df: pd.DataFrame, minimo: float) -> pd.DataFrame:
    """Filtra ações por ROE mínimo (decimal)."""
    _ensure_column(df, "roe")
    if minimo < 0:
        raise FilterError("Valor mínimo de ROE não pode ser negativo.")

    mask = df["roe"].fillna(0) >= minimo
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_roic(df: pd.DataFrame, minimo: float) -> pd.DataFrame:
    """Filtra ações por ROIC mínimo (decimal)."""
    _ensure_column(df, "roic")
    if minimo < 0:
        raise FilterError("Valor mínimo de ROIC não pode ser negativo.")

    mask = df["roic"].fillna(0) >= minimo
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_setor(df: pd.DataFrame, setores: Iterable[str]) -> pd.DataFrame:
    """
    Filtra ações por setor.

    Parameters
    ----------
    df:
        DataFrame com coluna 'setor' (se disponível).
    setores:
        Lista de setores desejados.

    Returns
    -------
    pandas.DataFrame
        DataFrame filtrado.
    """
    _ensure_column(df, "setor")

    setores_list = [s.strip() for s in setores]
    if not setores_list:
        raise FilterError("Lista de setores não pode ser vazia.")

    mask = df["setor"].astype(str).isin(setores_list)
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_divida_patrimonio_max(
    df: pd.DataFrame,
    maximo: float,
) -> pd.DataFrame:
    """
    Filtra ações por Dívida Bruta / Patrimônio Líquido máxima.

    Parameters
    ----------
    df:
        DataFrame com coluna 'divida_patrimonio'.
    maximo:
        Valor máximo aceitável (ex.: 0.5 = 50% do PL).

    Returns
    -------
    pandas.DataFrame
        DataFrame filtrado.
    """
    _ensure_column(df, "divida_patrimonio")
    if maximo < 0:
        raise FilterError("Valor máximo de dívida/patrimônio não pode ser negativo.")

    mask = df["divida_patrimonio"].fillna(maximo + 1) <= maximo
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_margem_liquida(
    df: pd.DataFrame,
    minimo: float,
) -> pd.DataFrame:
    """
    Filtra ações por Margem Líquida mínima.

    Parameters
    ----------
    df:
        DataFrame com coluna 'margem_liquida' (decimal).
    minimo:
        Valor mínimo da margem (ex.: 0.10 = 10%).

    Returns
    -------
    pandas.DataFrame
        DataFrame filtrado.
    """
    _ensure_column(df, "margem_liquida")
    mask = df["margem_liquida"].fillna(0) >= minimo
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_preco_max(df: pd.DataFrame, maximo: float) -> pd.DataFrame:
    """
    Filtra ações por preço máximo.

    Útil para quem deseja focar em ações com preço unitário mais baixo.

    Parameters
    ----------
    df:
        DataFrame com coluna 'preco'.
    maximo:
        Preço máximo em reais.

    Returns
    -------
    pandas.DataFrame
        DataFrame filtrado.
    """
    _ensure_column(df, "preco")
    if maximo <= 0:
        raise FilterError("Preço máximo deve ser maior que zero.")

    mask = df["preco"].fillna(maximo + 1) <= maximo
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_liquidez_min(df: pd.DataFrame, minimo: float) -> pd.DataFrame:
    """
    Filtra ações por liquidez mínima em 2 meses.

    Parameters
    ----------
    df:
        DataFrame com coluna 'liquidez_2m'.
    minimo:
        Volume mínimo negociado (ex.: 1_000_000).

    Returns
    -------
    pandas.DataFrame
        DataFrame filtrado.
    """
    _ensure_column(df, "liquidez_2m")
    if minimo < 0:
        raise FilterError("Liquidez mínima não pode ser negativa.")

    mask = df["liquidez_2m"].fillna(0) >= minimo
    return df.loc[mask].reset_index(drop=True)


def filtrar_por_barsi_score_min(
    df: pd.DataFrame,
    minimo: float,
) -> pd.DataFrame:
    """
    Filtra ações por Barsi Score mínimo.

    Parameters
    ----------
    df:
        DataFrame com coluna 'barsi_score'.
    minimo:
        Valor mínimo de score (0 a 1).

    Returns
    -------
    pandas.DataFrame
        DataFrame filtrado.
    """
    _ensure_column(df, "barsi_score")
    if not 0 <= minimo <= 1:
        raise FilterError("Barsi Score mínimo deve estar entre 0 e 1.")

    mask = df["barsi_score"].fillna(0) >= minimo
    return df.loc[mask].reset_index(drop=True)
