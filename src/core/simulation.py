"""
Simulador de aportes mensais no estilo Método Barsi.

Pensado para Python 3.12.10.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.utils.exceptions import SimulationError


@dataclass(slots=True)
class SimulationParams:
    """
    Parâmetros básicos para simulação de aportes.

    Attributes
    ----------
    ticker:
        Código da ação (ex.: "BBAS3").
    aporte_mensal:
        Valor aportado todo mês (em reais).
    anos:
        Duração da simulação em anos.
    crescimento_preco_anual:
        Crescimento percentual anual do preço (ex.: 0.05 para 5%).
    dy_anual_override:
        Caso queira fixar um DY anual específico, use este valor.
        Se None, será usado o dy do DataFrame (coluna 'dy').
    """

    ticker: str
    aporte_mensal: float
    anos: int
    crescimento_preco_anual: float = 0.0
    dy_anual_override: float | None = None


def simulate_barsi_style(
    df: pd.DataFrame,
    params: SimulationParams,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """
    Realiza uma simulação simples de aportes mensais e reinvestimento
    de dividendos para uma única ação.

    Hipóteses simplificadas:
    - Preço segue uma taxa de crescimento anual fixa.
    - DY anual é constante (da coluna 'dy' ou override).
    - Dividendos são pagos mensalmente de forma uniforme (dy_anual / 12).

    Parameters
    ----------
    df:
        DataFrame com colunas 'ticker', 'preco' e 'dy'.
    params:
        Parâmetros da simulação.

    Returns
    -------
    (dataframe, resumo)
        DataFrame com a evolução mensal e um dicionário de resumo.

    Raises
    ------
    SimulationError
        Se a ação não for encontrada ou se os dados estiverem incompletos.
    """
    if df is None or df.empty:
        raise SimulationError("DataFrame vazio para simulação.")

    df_ticker = df[df["ticker"] == params.ticker].copy()
    if df_ticker.empty:
        raise SimulationError(f"Ação '{params.ticker}' não encontrada.")

    preco_inicial = float(df_ticker["preco"].iloc[0])
    if np.isnan(preco_inicial) or preco_inicial <= 0:
        raise SimulationError(
            "Preço inicial inválido para a ação selecionada.")

    if params.dy_anual_override is not None:
        dy_anual = params.dy_anual_override
    else:
        if "dy" not in df_ticker.columns:
            raise SimulationError("Coluna 'dy' ausente no DataFrame.")
        dy_anual = float(df_ticker["dy"].iloc[0])
        if np.isnan(dy_anual) or dy_anual < 0:
            raise SimulationError("DY anual inválido para a ação selecionada.")

    meses = params.anos * 12
    crescimento_mensal = (1 + params.crescimento_preco_anual) ** (1 / 12) - 1
    dy_mensal = dy_anual / 12.0

    registros: list[dict[str, float]] = []

    qtd_cotas = 0.0
    valor_carteira = 0.0
    caixa_dividendos = 0.0

    preco_atual = preco_inicial

    for mes in range(1, meses + 1):
        # Atualiza preço
        if mes > 1:
            preco_atual *= (1 + crescimento_mensal)

        # Dividendos do mês
        dividendos_mes = qtd_cotas * preco_atual * dy_mensal

        # Aporte + dividendos são reinvestidos
        caixa_dividendos += dividendos_mes
        aporte_total = params.aporte_mensal + caixa_dividendos

        # Compra de cotas (inteiras ou fracionárias, aqui permitimos fracionárias)
        novas_cotas = aporte_total / preco_atual
        qtd_cotas += novas_cotas
        caixa_dividendos = 0.0

        valor_carteira = qtd_cotas * preco_atual
        total_aportado = params.aporte_mensal * mes

        registros.append(
            {
                "mes": mes,
                "preco": preco_atual,
                "qtd_cotas": qtd_cotas,
                "valor_carteira": valor_carteira,
                "total_aportado": total_aportado,
            },
        )

    df_sim = pd.DataFrame(registros)

    resumo = {
        "ticker": params.ticker,
        "meses": meses,
        "total_aportado": float(df_sim["total_aportado"].iloc[-1]),
        "valor_final_carteira": float(df_sim["valor_carteira"].iloc[-1]),
        "qtd_cotas_final": float(df_sim["qtd_cotas"].iloc[-1]),
        "preco_final": float(df_sim["preco"].iloc[-1]),
    }

    return df_sim, resumo
