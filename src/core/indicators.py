"""
Cálculo e normalização de indicadores derivados para o Método Barsi.

Pensado para Python 3.12.10.
"""

from __future__ import annotations

from typing import Final

import pandas as pd

from src.utils.helpers import (
    min_max_normalize,
    inverse_min_max_normalize,
)


def build_normalized_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cria colunas de indicadores normalizados (0 a 1) para uso no Barsi Score.

    Indicadores considerados:
    - dy_norm (quanto maior o DY, melhor)
    - p_vp_norm (quanto menor o P/VP, melhor)
    - roe_norm
    - roic_norm
    - margem_liquida_norm
    - divida_patrimonio_norm (quanto menor a dívida, melhor)
    - crescimento_receita_5a_norm
    
    
    Parameters
    ----------
    df:
        DataFrame já pré-processado.

    Returns
    -------
    pandas.DataFrame
        DataFrame com colunas normalizadas adicionadas.
    """
    df = df.copy()

    if "dy" in df.columns:
        df["dy_norm"] = min_max_normalize(df["dy"])
    if "p_vp" in df.columns:
        df["p_vp_norm"] = inverse_min_max_normalize(df["p_vp"])
    if "roe" in df.columns:
        df["roe_norm"] = min_max_normalize(df["roe"])
    if "roic" in df.columns:
        df["roic_norm"] = min_max_normalize(df["roic"])
    if "margem_liquida" in df.columns:
        df["margem_liquida_norm"] = min_max_normalize(df["margem_liquida"])
    if "divida_patrimonio" in df.columns:
        df["divida_patrimonio_norm"] = inverse_min_max_normalize(
            df["divida_patrimonio"],
        )
    if "crescimento_receita_5a" in df.columns:
        df["crescimento_receita_5a_norm"] = min_max_normalize(
            df["crescimento_receita_5a"],
        )

    return df
