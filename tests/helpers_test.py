import pandas as pd

from src.utils.helpers import (
    parse_brazilian_number,
    parse_percentage,
    safe_numeric_series,
)


def test_parse_brazilian_number_basic():
    assert parse_brazilian_number("3,42") == 3.42
    assert parse_brazilian_number("1.234,56") == 1234.56
    assert parse_brazilian_number("0") == 0.0
    assert parse_brazilian_number("") is None


def test_parse_percentage_basic():
    assert parse_percentage("10,00%") == 0.10
    assert parse_percentage("0,00%") == 0.0


def test_safe_numeric_series_percentage():
    s = pd.Series(["10,00%", "0,00%", ""])
    result = safe_numeric_series(s, as_percentage=True)
    assert result.iloc[0] == 0.10
    assert result.iloc[1] == 0.0
    assert result.isna().iloc[2]
