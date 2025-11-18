import pandas as pd
import pytest
import requests

from src.data.fundamentus_client import (
    FUNDAMENTUS_URL,
    FundamentusError,
    fetch_fundamentus_hard,
)


class DummyResponse:
    def __init__(self, text: str, status_code: int = 200):
        self.text = text
        self.status_code = status_code
        self.content = text.encode("utf-8")


HTML_DUMMY = """
<table>
    <tr>
        <th>Papel</th><th>Cotação</th><th>P/L</th><th>P/VP</th><th>Div.Yield</th>
    </tr>
    <tr>
        <td>TEST3</td><td>10,00</td><td>5,00</td><td>1,2</td><td>6,00%</td>
    </tr>
</table>
"""


def test_fetch_fundamentus_hard_success(monkeypatch):
    def fake_get(url, headers=None, timeout=None):
        assert url == FUNDAMENTUS_URL
        return DummyResponse(HTML_DUMMY)

    monkeypatch.setattr(requests, "get", fake_get)

    response = fetch_fundamentus_hard()
    assert isinstance(response.data, pd.DataFrame)
    assert not response.data.empty


def test_fetch_fundamentus_hard_http_error(monkeypatch):
    def fake_get(url, headers=None, timeout=None):
        return DummyResponse("Erro", status_code=500)

    monkeypatch.setattr(requests, "get", fake_get)

    with pytest.raises(FundamentusError):
        fetch_fundamentus_hard()
