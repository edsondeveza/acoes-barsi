"""
Pré-processamento dos dados brutos obtidos do Fundamentus.

Responsabilidades:
- Normalizar nomes de colunas.
- Converter números no formato brasileiro para float.
- Converter percentuais para decimal.
- Remover colunas irrelevantes (para o Método Barsi).
- Eliminar ações sem liquidez.
- Lidar com valores nulos.
- Retornar um DataFrame padronizado para as próximas etapas.

Pensado para Python 3.12.10.
"""

from __future__ import annotations

from typing import Final

import pandas as pd

from src.utils.exceptions import DataPreprocessingError
from src.utils.helpers import safe_numeric_series

# Mapeamento das colunas do Fundamentus -> nomes internos
COLUMN_MAPPING: Final[dict[str, str]] = {
    "Papel": "ticker",
    "Cotação": "preco",
    "P/L": "p_l",
    "P/VP": "p_vp",
    "Div.Yield": "dy",
    "ROE": "roe",
    "ROIC": "roic",
    "Mrg. Líq.": "margem_liquida",
    "Mrg Ebit": "margem_ebit",
    "Liq.2meses": "liquidez_2m",
    "Patrim. Líq": "patrimonio_liquido",
    "Dív.Brut/ Patrim.": "divida_patrimonio",
    "Cresc. Rec.5a": "crescimento_receita_5a",
    # Outras colunas podem ser adicionadas aqui se forem necessárias
}

# Colunas ESSENCIAIS (Setor é opcional)
ESSENTIAL_COLUMNS: Final[set[str]] = {
    "Papel",
    "Cotação",
    "P/L",
    "P/VP",
    "Div.Yield",
    "ROE",
    "ROIC",
    "Mrg. Líq.",
    "Mrg Ebit",
    "Liq.2meses",
    "Patrim. Líq",
    "Dív.Brut/ Patrim.",
    "Cresc. Rec.5a",
}

# Colunas numéricas que são porcentagens
PERCENT_COLUMNS: Final[list[str]] = [
    "dy",
    "roe",
    "roic",
    "margem_liquida",
    "margem_ebit",
    "crescimento_receita_5a",
]

# Colunas numéricas que são números "normais" (não %)
NUMERIC_COLUMNS: Final[list[str]] = [
    "preco",
    "p_l",
    "p_vp",
    "liquidez_2m",
    "patrimonio_liquido",
    "divida_patrimonio",
]


def _rename_and_select_columns(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Renomeia colunas com base no mapeamento e seleciona apenas as necessárias.

    Parameters
    ----------
    df_raw:
        DataFrame bruto vindo do Fundamentus.

    Returns
    -------
    pandas.DataFrame
        DataFrame com colunas renomeadas e selecionadas.

    Raises
    ------
    DataPreprocessingError
        Se colunas essenciais estiverem ausentes.
    """
    # Verifica somente colunas essenciais (Setor é opcional)
    missing_essential = [col for col in ESSENTIAL_COLUMNS if col not in df_raw.columns]
    if missing_essential:
        raise DataPreprocessingError(
            "Colunas essenciais ausentes no DataFrame bruto: "
            + ", ".join(missing_essential),
        )

    # Seleciona apenas colunas que realmente existem no df_raw
    selected_cols = [col for col in COLUMN_MAPPING.keys() if col in df_raw.columns]

    df = df_raw[selected_cols].copy()
    df.rename(columns=COLUMN_MAPPING, inplace=True)

    return df


def _convert_numeric_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Converte colunas numéricas (com e sem %) para float.

    Parameters
    ----------
    df:
        DataFrame com colunas já renomeadas.

    Returns
    -------
    pandas.DataFrame
        DataFrame com colunas numéricas convertidas.
    """
    for col in PERCENT_COLUMNS:
        if col in df.columns:
            df[col] = safe_numeric_series(df[col], as_percentage=True)

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = safe_numeric_series(df[col], as_percentage=False)

    return df


def _clean_ticker(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpa a coluna de ticker (Papel).

    Parameters
    ----------
    df:
        DataFrame com coluna 'ticker'.

    Returns
    -------
    pandas.DataFrame
        DataFrame com ticker limpo.
    """
    df["ticker"] = df["ticker"].astype(str).str.strip().str.upper()
    return df


def _drop_no_liquidity(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove ações sem liquidez (Liq.2meses == 0 ou nula).

    Parameters
    ----------
    df:
        DataFrame já convertido para float.

    Returns
    -------
    pandas.DataFrame
        DataFrame apenas com ações que possuem alguma liquidez.
    """
    if "liquidez_2m" not in df.columns:
        return df

    mask = df["liquidez_2m"].fillna(0) > 0
    return df.loc[mask].reset_index(drop=True)


def _handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Trata valores nulos de forma conservadora.

    Estratégia:
    - Não preenche com médias (para não distorcer o método).
    - Apenas garante que colunas essenciais não sejam todas nulas.

    Parameters
    ----------
    df:
        DataFrame com conversões aplicadas.

    Returns
    -------
    pandas.DataFrame
        DataFrame após tratamento básico de nulos.
    """
    # Podemos, se necessário, descartar linhas totalmente vazias
    df = df.dropna(how="all")

    return df.reset_index(drop=True)


def preprocess_fundamentus_dataframe(df_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Pipeline principal de pré-processamento do DataFrame do Fundamentus.

    Parameters
    ----------
    df_raw:
        DataFrame bruto vindo de FundamentusResponse.data.

    Returns
    -------
    pandas.DataFrame
        DataFrame padronizado com colunas numéricas convertidas e
        ações sem liquidez removidas.

    Raises
    ------
    DataPreprocessingError
        Se o DataFrame for vazio ou estiver faltando colunas essenciais.
    """
    if df_raw is None or df_raw.empty:
        raise DataPreprocessingError(
            "DataFrame bruto do Fundamentus está vazio.",
        )

    df = _rename_and_select_columns(df_raw)
    df = _clean_ticker(df)
    df = _convert_numeric_columns(df)
    df = _drop_no_liquidity(df)
    df = _handle_missing_values(df)

    if df.empty:
        raise DataPreprocessingError(
            "Após o pré-processamento não restaram ações válidas. "
            "Verifique se os filtros de liquidez não estão muito restritivos.",
        )

    return df
