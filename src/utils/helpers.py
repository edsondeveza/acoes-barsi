"""
Funções utilitárias gerais.

Inclui conversão de números no formato brasileiro, porcentagens e
normalização de nomes de colunas.

Pensado para Python 3.12.10.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def normalize_column_name(name: str) -> str:
    """
    Normaliza o nome da coluna para minúsculas e formato snake_case simples.

    Exemplos
    --------
    "Div.Yield" -> "div_yield"
    "Mrg. Líq." -> "mrg_liq"
    "Dív.Brut/ Patrim." -> "div_brut_patrim"

    Parameters
    ----------
    name:
        Nome original da coluna.

    Returns
    -------
    str
        Nome normalizado.
    """
    normalized = (
        name.strip()
        .lower()
        .replace("ç", "c")
        .replace("ã", "a")
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ê", "e")
        .replace("ô", "o")
        .replace("%", "")
        .replace(".", "")
        .replace("/", "_")
        .replace(" ", "_")
    )
    while "__" in normalized:
        normalized = normalized.replace("__", "_")
    return normalized


def parse_brazilian_number(value: Any) -> float | None:
    """
    Converte um número em formato brasileiro para float.

    Exemplos
    --------
    "3,42"       -> 3.42
    "1.234,56"   -> 1234.56
    "0" ou "0,0" -> 0.0
    "" ou "-"    -> None

    Parameters
    ----------
    value:
        Valor original em string, float, int ou None.

    Returns
    -------
    float | None
        Valor convertido ou None se não for possível converter.
    """
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None

    if isinstance(value, (int, float)):
        return float(value)

    text = str(value).strip()
    if text in {"", "-", "--"}:
        return None

    # Remove símbolo de percentual caso apareça aqui
    text = text.replace("%", "").strip()

    # Remove pontos de milhar e troca vírgula por ponto
    text = text.replace(".", "").replace(",", ".")

    try:
        return float(text)
    except ValueError:
        return None


def parse_percentage(value: Any) -> float | None:
    """
    Converte texto de porcentagem brasileira para número decimal.

    Exemplos
    --------
    "10,72%" -> 0.1072
    "0,00%"  -> 0.0

    Parameters
    ----------
    value:
        Valor de entrada.

    Returns
    -------
    float | None
        Porcentagem em formato decimal (0 a 1) ou None.
    """
    number = parse_brazilian_number(value)
    if number is None:
        return None
    return number / 100.0


def safe_numeric_series(
    series: pd.Series,
    *,
    as_percentage: bool = False,
) -> pd.Series:
    """
    Converte uma Series de strings em float, lidando com formato brasileiro.

    Parameters
    ----------
    series:
        Série original.
    as_percentage:
        Se True, interpreta os valores como porcentagem (usa parse_percentage).

    Returns
    -------
    pandas.Series
        Série float, com np.nan para valores não convertíveis.
    """
    if as_percentage:
        converted = series.map(parse_percentage)
    else:
        converted = series.map(parse_brazilian_number)

    return pd.to_numeric(converted, errors="coerce")


def min_max_normalize(series: pd.Series) -> pd.Series:
    """
    Normaliza uma série numérica entre 0 e 1 usando min-max.

    Se todos os valores forem iguais, retorna 1.0 para não quebrar o score.

    Parameters
    ----------
    series:
        Série numérica.

    Returns
    -------
    pandas.Series
        Série normalizada entre 0 e 1.
    """
    s = series.astype(float)
    min_val = float(s.min())
    max_val = float(s.max())

    if np.isnan(min_val) or np.isnan(max_val):
        return pd.Series(np.nan, index=s.index)

    if max_val == min_val:
        return pd.Series(1.0, index=s.index)

    return (s - min_val) / (max_val - min_val)


def inverse_min_max_normalize(series: pd.Series) -> pd.Series:
    """
    Normalização min-max invertida, onde valores menores são melhores.

    Retorna 1 - min_max_normalize(series).

    Parameters
    ----------
    series:
        Série numérica.

    Returns
    -------
    pandas.Series
        Série normalizada invertida entre 0 e 1.
    """
    return 1.0 - min_max_normalize(series)
