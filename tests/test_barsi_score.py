import pandas as pd

from src.core.barsi_score import BarsiWeights, calculate_barsi_score


def test_barsi_score_basic():
    df = pd.DataFrame(
        {
            "ticker": ["AAA3", "BBB3"],
            "preco": [10.0, 20.0],
            "dy": [0.08, 0.04],
            "p_vp": [1.0, 2.0],
            "roe": [0.15, 0.10],
            "roic": [0.12, 0.08],
            "margem_liquida": [0.20, 0.10],
            "divida_patrimonio": [0.50, 1.00],
            "crescimento_receita_5a": [0.05, 0.02],
        },
    )

    df_scored = calculate_barsi_score(df, BarsiWeights())
    assert "barsi_score" in df_scored.columns
    assert "barsi_rank" in df_scored.columns
    # A primeira ação deve ter rank 1
    assert df_scored.loc[0, "barsi_rank"] == 1
