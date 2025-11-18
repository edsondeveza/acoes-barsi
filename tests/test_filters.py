import pandas as pd
import pytest

from src.core.filters import (
    filtrar_por_dy,
    filtrar_por_roe,
    filtrar_por_roic,
    filtrar_por_setor,
    filtrar_por_divida_patrimonio_max,
    filtrar_por_margem_liquida,
    filtrar_por_preco_max,
    filtrar_por_liquidez_min,
    filtrar_por_barsi_score_min,
)
from src.utils.exceptions import FilterError


def _make_base_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "ticker": ["AAA3", "BBB3", "CCC3"],
            "dy": [0.05, 0.08, None],
            "roe": [0.10, 0.20, 0.05],
            "roic": [0.08, 0.15, 0.03],
            "setor": ["Financeiro", "Energia", "Consumo"],
            "divida_patrimonio": [0.3, 0.6, None],
            "margem_liquida": [0.12, 0.05, 0.18],
            "preco": [10.0, 55.0, None],
            "liquidez_2m": [1_000_000, 500_000, 2_000_000],
            "barsi_score": [0.25, 0.55, 0.80],
        },
    )


def test_filtrar_por_dy_basic():
    df = _make_base_df()
    result = filtrar_por_dy(df, minimo=0.06)
    # Apenas a linha com dy 0.08 deve permanecer
    assert len(result) == 1
    assert result["ticker"].iloc[0] == "BBB3"


def test_filtrar_por_dy_negative_raises():
    df = _make_base_df()
    with pytest.raises(FilterError):
        filtrar_por_dy(df, minimo=-0.01)


def test_filtrar_por_dy_missing_column_raises():
    df = _make_base_df().drop(columns=["dy"])
    with pytest.raises(FilterError):
        filtrar_por_dy(df, minimo=0.05)


def test_filtrar_por_roe_basic():
    df = _make_base_df()
    result = filtrar_por_roe(df, minimo=0.15)
    assert set(result["ticker"]) == {"BBB3"}


def test_filtrar_por_roe_negative_raises():
    df = _make_base_df()
    with pytest.raises(FilterError):
        filtrar_por_roe(df, minimo=-0.1)


def test_filtrar_por_roic_basic():
    df = _make_base_df()
    result = filtrar_por_roic(df, minimo=0.10)
    # Apenas a segunda linha (0.15) atende
    assert list(result["ticker"]) == ["BBB3"]


def test_filtrar_por_setor_basic():
    df = _make_base_df()
    result = filtrar_por_setor(df, setores=["Financeiro", "Consumo"])
    assert set(result["ticker"]) == {"AAA3", "CCC3"}


def test_filtrar_por_setor_stripping_and_error_on_empty():
    df = _make_base_df()
    # Espaços extras devem ser tratados
    result = filtrar_por_setor(df, setores=[" Financeiro "])
    assert list(result["ticker"]) == ["AAA3"]

    # Lista vazia deve disparar erro
    with pytest.raises(FilterError):
        filtrar_por_setor(df, setores=[])


def test_filtrar_por_divida_patrimonio_max_basic():
    df = _make_base_df()
    result = filtrar_por_divida_patrimonio_max(df, maximo=0.5)
    # 0.3 passa, 0.6 não; None vira max+1 e também não passa
    assert list(result["ticker"]) == ["AAA3"]


def test_filtrar_por_divida_patrimonio_max_negative_raises():
    df = _make_base_df()
    with pytest.raises(FilterError):
        filtrar_por_divida_patrimonio_max(df, maximo=-0.1)


def test_filtrar_por_margem_liquida_basic():
    df = _make_base_df()
    result = filtrar_por_margem_liquida(df, minimo=0.10)
    # 0.12 e 0.18 >= 0.10
    assert set(result["ticker"]) == {"AAA3", "CCC3"}


def test_filtrar_por_preco_max_basic_and_invalid():
    df = _make_base_df()
    result = filtrar_por_preco_max(df, maximo=20.0)
    # 10.0 passa; 55.0 não; None vira max+1 e não passa
    assert list(result["ticker"]) == ["AAA3"]

    with pytest.raises(FilterError):
        filtrar_por_preco_max(df, maximo=0.0)


def test_filtrar_por_liquidez_min_basic_and_negative():
    df = _make_base_df()
    result = filtrar_por_liquidez_min(df, minimo=800_000)
    # 1_000_000 e 2_000_000 passam
    assert set(result["ticker"]) == {"AAA3", "CCC3"}

    with pytest.raises(FilterError):
        filtrar_por_liquidez_min(df, minimo=-1.0)


def test_filtrar_por_barsi_score_min_basic_and_invalid_range():
    df = _make_base_df()
    result = filtrar_por_barsi_score_min(df, minimo=0.5)
    # 0.55 e 0.80 >= 0.5
    assert set(result["ticker"]) == {"BBB3", "CCC3"}

    # Valores fora de [0, 1] devem gerar erro
    with pytest.raises(FilterError):
        filtrar_por_barsi_score_min(df, minimo=1.5)
    with pytest.raises(FilterError):
        filtrar_por_barsi_score_min(df, minimo=-0.1)
