import pandas as pd

from src.core.preprocessing import preprocess_fundamentus_dataframe


def test_preprocess_basic_flow():
    data = {
        "Papel": ["TEST3"],
        "Cotação": ["10,00"],
        "P/L": ["5,00"],
        "P/VP": ["1,20"],
        "Div.Yield": ["6,00%"],
        "ROE": ["15,00%"],
        "ROIC": ["10,00%"],
        "Mrg. Líq.": ["20,00%"],
        "Mrg Ebit": ["25,00%"],
        "Liq.2meses": ["100000"],
        "Patrim. Líq": ["1000000"],
        "Dív.Brut/ Patrim.": ["0,50"],
        "Cresc. Rec.5a": ["8,00%"],
    }
    df_raw = pd.DataFrame(data)
    df_clean = preprocess_fundamentus_dataframe(df_raw)

    assert "ticker" in df_clean.columns
    assert "dy" in df_clean.columns
    assert df_clean["dy"].iloc[0] == 0.06
