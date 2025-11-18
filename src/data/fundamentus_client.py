"""
Módulo de acesso aos dados de ações do site Fundamentus.

Este módulo foi escrito para Python 3.12.10 e segue as recomendações:
- PEP8 (estilo de código)
- PEP257 (docstrings)
- Tipagem moderna (list[str], dict[str, str] etc.)
- Funções puras sempre que possível

Responsabilidades principais:
- Fazer requisição HTTP ao Fundamentus com headers de navegador real.
- Tratar erros de rede, timeout, HTTP e mudança de layout.
- Fazer o parsing da tabela de ações com pandas.read_html().
- Retornar os dados como strings para limpeza posterior
  (módulo core.preprocessing).
- Fornecer duas formas de acesso:
    - Hard fail: levanta FundamentusError em qualquer problema.
    - Soft fail: captura erros e devolve DataFrame vazio.

Uso típico (hard fail):

    from src.data.fundamentus_client import fetch_fundamentus_hard

    response = fetch_fundamentus_hard()
    df_raw = response.data

Uso típico (soft fail):

    from src.data.fundamentus_client import fetch_fundamentus_soft

    response = fetch_fundamentus_soft()
    if response.data.empty:
        # Exibir mensagem amigável no Streamlit
        ...

"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Final

import logging

import pandas as pd
import requests
from requests import Response
from requests.exceptions import RequestException
import io 

# URL padrão da tabela de ações do Fundamentus
FUNDAMENTUS_URL: Final[str] = "https://www.fundamentus.com.br/resultado.php"

# Conjunto mínimo de colunas esperadas.
# Se o layout mudar a ponto de essas colunas sumirem,
# consideramos como alteração de layout.
EXPECTED_COLUMNS: Final[set[str]] = {
    "Papel",
    "Cotação",
    "P/L",
    "P/VP",
    "Div.Yield",
}

LOGGER = logging.getLogger(__name__)


class FundamentusError(Exception):
    """Erro base para falhas ao acessar ou interpretar dados do Fundamentus."""

    def __init__(self, message: str, *, cause: Exception | None = None) -> None:
        super().__init__(message)
        self.cause = cause


@dataclass(slots=True)
class FundamentusResponse:
    """
    Representa a resposta padronizada do cliente Fundamentus.

    Attributes
    ----------
    data:
        DataFrame com os dados brutos da tabela de ações. Todas as
        colunas são retornadas como strings para limpeza posterior.
    fetched_at:
        Data e hora da coleta em UTC.
    source_url:
        URL completa utilizada para obter os dados.
    user_agent:
        User-Agent usado na requisição HTTP.
    meta:
        Dicionário opcional com metadados adicionais (por exemplo,
        tempo de resposta, tamanho da tabela etc.).
    """

    data: pd.DataFrame
    fetched_at: datetime
    source_url: str
    user_agent: str
    meta: dict[str, Any]


def _build_headers() -> dict[str, str]:
    """
    Constroi headers HTTP semelhantes aos de um navegador real.

    Returns
    -------
    dict[str, str]
        Headers para serem usados na requisição HTTP.
    """
    return {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.fundamentus.com.br/",
        "Connection": "keep-alive",
    }


def _request_fundamentus_page(
    *,
    url: str = FUNDAMENTUS_URL,
    timeout: float = 15.0,
) -> Response:
    """
    Faz a requisição HTTP ao Fundamentus.

    Parameters
    ----------
    url:
        URL alvo (por padrão, a tabela de resultado).
    timeout:
        Tempo máximo de espera da resposta em segundos.

    Returns
    -------
    requests.Response
        Objeto de resposta HTTP.

    Raises
    ------
    FundamentusError
        Se ocorrer qualquer erro de rede, timeout ou status != 200.
    """
    headers = _build_headers()
    try:
        LOGGER.debug("Solicitando página do Fundamentus em %s", url)
        response = requests.get(url, headers=headers, timeout=timeout)
    except RequestException as exc:
        msg = "Falha ao conectar ao site Fundamentus."
        LOGGER.error("%s Detalhes: %s", msg, exc)
        raise FundamentusError(msg, cause=exc) from exc

    if response.status_code != 200:
        msg = (
            "Fundamentus retornou um código de status inesperado: "
            f"{response.status_code}."
        )
        LOGGER.error(msg)
        raise FundamentusError(msg)

    if not response.text:
        msg = "Resposta do Fundamentus veio vazia."
        LOGGER.error(msg)
        raise FundamentusError(msg)

    return response


def _parse_fundamentus_table(html: str) -> pd.DataFrame:
    """
    Faz o parsing da tabela principal de ações a partir do HTML.

    Parameters
    ----------
    html:
        Conteúdo HTML completo da página.

    Returns
    -------
    pandas.DataFrame
        DataFrame com a tabela bruta de ações. Todas as colunas são
        convertidas para string para que a limpeza seja feita em
        core.preprocessing.

    Raises
    ------
    FundamentusError
        Se não for possível encontrar a tabela ou se o layout tiver
        mudado significativamente.
    """
    try:
        # Envolve o HTML em um StringIO para evitar FutureWarning
        html_buffer = io.StringIO(html)
        tables = pd.read_html(html_buffer)  # type: ignore[call-arg]
    except (ValueError, ImportError) as exc:
        msg = "Não foi possível interpretar a tabela HTML do Fundamentus."
        LOGGER.error("%s Detalhes: %s", msg, exc)
        raise FundamentusError(msg, cause=exc) from exc

    if not tables:
        msg = "Nenhuma tabela encontrada na página do Fundamentus."
        LOGGER.error(msg)
        raise FundamentusError(msg)

    df = tables[0]

    # Garantir que todas as colunas sejam strings para limpeza posterior.
    df = df.astype(str)

    # Verificar se as colunas esperadas estão presentes (detecção
    # simples de mudança de layout).
    missing_columns = EXPECTED_COLUMNS.difference(set(df.columns))
    if missing_columns:
        msg = (
            "Layout do Fundamentus parece ter sido alterado. "
            f"Colunas ausentes: {', '.join(sorted(missing_columns))}."
        )
        LOGGER.error(msg)
        raise FundamentusError(msg)

    return df


def _build_response(
    df: pd.DataFrame,
    *,
    url: str,
    user_agent: str,
    extra_meta: dict[str, Any] | None = None,
) -> FundamentusResponse:
    """
    Constrói o objeto FundamentusResponse com metadados padrão.

    Parameters
    ----------
    df:
        DataFrame com os dados brutos em formato string.
    url:
        URL utilizada na coleta.
    user_agent:
        User-Agent usado na requisição.
    extra_meta:
        Metadados adicionais opcionais.

    Returns
    -------
    FundamentusResponse
        Objeto pronto para consumo pelos módulos de core.
    """
    meta: dict[str, Any] = {
        "row_count": int(df.shape[0]),
        "column_count": int(df.shape[1]),
    }
    if extra_meta:
        meta.update(extra_meta)

    return FundamentusResponse(
        data=df,
        fetched_at=datetime.now(timezone.utc),
        source_url=url,
        user_agent=user_agent,
        meta=meta,
    )


def fetch_fundamentus(
    *,
    url: str = FUNDAMENTUS_URL,
    timeout: float = 15.0,
    hard_fail: bool = True,
) -> FundamentusResponse:
    """
    Função de alto nível para buscar a tabela de ações do Fundamentus.

    Parameters
    ----------
    url:
        URL alvo da tabela de ações.
    timeout:
        Tempo máximo de espera em segundos.
    hard_fail:
        Se True, qualquer erro gera FundamentusError.
        Se False, erros são logados e um DataFrame vazio é retornado.

    Returns
    -------
    FundamentusResponse
        Objeto contendo o DataFrame e metadados.

    Raises
    ------
    FundamentusError
        Se hard_fail for True e ocorrer qualquer problema.
    """
    headers = _build_headers()
    try:
        response = _request_fundamentus_page(url=url, timeout=timeout)
        df = _parse_fundamentus_table(response.text)
        return _build_response(
            df,
            url=url,
            user_agent=headers["User-Agent"],
            extra_meta={
                "status_code": response.status_code,
                "content_length": len(response.content),
            },
        )
    except FundamentusError as exc:
        if hard_fail:
            # Propaga o erro para ser tratado pela camada superior
            raise

        LOGGER.warning(
            "Erro ao buscar dados do Fundamentus em modo soft_fail: %s",
            exc,
        )
        empty_df = pd.DataFrame()
        return _build_response(
            empty_df,
            url=url,
            user_agent=headers["User-Agent"],
            extra_meta={"error": str(exc)},
        )


def fetch_fundamentus_hard(
    *,
    url: str = FUNDAMENTUS_URL,
    timeout: float = 15.0,
) -> FundamentusResponse:
    """
    Busca dados do Fundamentus em modo 'hard fail'.

    Em caso de qualquer erro (timeout, falta de internet, layout
    alterado, falha de parsing etc.), uma FundamentusError é levantada.

    Parameters
    ----------
    url:
        URL alvo da tabela de ações.
    timeout:
        Tempo máximo de espera em segundos.

    Returns
    -------
    FundamentusResponse
        Resposta com DataFrame e metadados.

    Raises
    ------
    FundamentusError
        Se ocorrer qualquer problema durante a coleta ou o parsing.
    """
    return fetch_fundamentus(url=url, timeout=timeout, hard_fail=True)


def fetch_fundamentus_soft(
    *,
    url: str = FUNDAMENTUS_URL,
    timeout: float = 15.0,
) -> FundamentusResponse:
    """
    Busca dados do Fundamentus em modo 'soft fail'.

    Em caso de erro, não levanta exceção; devolve um FundamentusResponse
    contendo um DataFrame vazio e detalhes do erro em meta["error"].

    Este modo é ideal para ser usado na camada de UI (Streamlit), onde
    você pode exibir mensagens amigáveis sem quebrar a aplicação.

    Parameters
    ----------
    url:
        URL alvo da tabela de ações.
    timeout:
        Tempo máximo de espera em segundos.

    Returns
    -------
    FundamentusResponse
        Resposta com DataFrame e metadados (ou DataFrame vazio em
        caso de erro).
    """
    return fetch_fundamentus(url=url, timeout=timeout, hard_fail=False)
