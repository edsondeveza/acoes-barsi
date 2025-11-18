"""
Cálculo do Barsi Score para cada ação (sem setor_perene).

Critérios usados:
- Dividend Yield
- P/VP
- ROE
- ROIC
- Margem Líquida
- Dívida Bruta/Patrimônio
- Crescimento da Receita

Pensado para Python 3.12.10.
"""

from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

from src.core.indicators import build_normalized_indicators
from src.utils.exceptions import ScoringError


@dataclass(slots=True)
class BarsiWeights:
    dy: float = 3.0
    p_vp: float = 2.0
    roe: float = 2.0
    roic: float = 2.0
    margem_liquida: float = 1.5
    divida_patrimonio: float = 1.0
    crescimento: float = 1.5

    @property
    def total(self) -> float:
        return (
            self.dy
            + self.p_vp
            + self.roe
            + self.roic
            + self.margem_liquida
            + self.divida_patrimonio
            + self.crescimento
        )


def calculate_barsi_score(
    df_preprocessed: pd.DataFrame,
    weights: BarsiWeights | None = None,
) -> pd.DataFrame:

    if df_preprocessed is None or df_preprocessed.empty:
        raise ScoringError("DataFrame pré-processado está vazio.")

    weights = weights or BarsiWeights()
    df = build_normalized_indicators(df_preprocessed)

    required_cols = [
        "dy_norm",
        "p_vp_norm",
        "roe_norm",
        "roic_norm",
        "margem_liquida_norm",
        "divida_patrimonio_norm",
        "crescimento_receita_5a_norm",
    ]

    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ScoringError(
            "Colunas normalizadas ausentes no DataFrame: " + ", ".join(missing)
        )

    score_raw = (
        df["dy_norm"] * weights.dy
        + df["p_vp_norm"] * weights.p_vp
        + df["roe_norm"] * weights.roe
        + df["roic_norm"] * weights.roic
        + df["margem_liquida_norm"] * weights.margem_liquida
        + df["divida_patrimonio_norm"] * weights.divida_patrimonio
        + df["crescimento_receita_5a_norm"] * weights.crescimento
    )

    df["barsi_score"] = score_raw / weights.total
    df = df.sort_values("barsi_score", ascending=False).reset_index(drop=True)
    df["barsi_rank"] = df.index + 1

    return df
