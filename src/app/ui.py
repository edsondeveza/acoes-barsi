"""
Componentes de UI (Streamlit) para o projeto Análise de Ações – Método Barsi.

Pensado para Python 3.12.10.
"""

from __future__ import annotations

from typing import Literal
import io

import pandas as pd
import plotly.express as px
import streamlit as st

from src.core.barsi_score import BarsiWeights, calculate_barsi_score
from src.core.preprocessing import preprocess_fundamentus_dataframe
from src.core.simulation import SimulationParams, simulate_barsi_style
from src.data.fundamentus_client import fetch_fundamentus_soft
from src.utils.exceptions import (
    DataPreprocessingError,
    ScoringError,
    SimulationError,
)


# ---------------------------------------------------------------------------
# Mapeamento de nomes de colunas para exibição amigável
# ---------------------------------------------------------------------------

COLUMN_LABELS = {
    # Básicos
    "ticker": "Ticker",
    "preco": "Preço (R$)",
    "p_l": "P/L",
    "p_vp": "P/VP",
    "dy": "Dividend Yield (%)",
    "roe": "ROE (%)",
    "roic": "ROIC (%)",
    "margem_liquida": "Margem Líquida (%)",
    "margem_ebit": "Margem EBIT (%)",
    "liquidez_2m": "Liquidez 2M (R$)",
    "patrimonio_liquido": "Patrimônio Líquido (R$)",
    "divida_patrimonio": "Dívida / Patrimônio",
    "crescimento_receita_5a": "Cresc. Receita 5 anos (%)",

    # Normalizados (para score)
    "dy_norm": "Dividend Yield (normalizado)",
    "p_vp_norm": "P/VP (normalizado)",
    "roe_norm": "ROE (normalizado)",
    "roic_norm": "ROIC (normalizado)",
    "margem_liquida_norm": "Margem Líquida (normalizada)",
    "divida_patrimonio_norm": "Dívida / Patrimônio (normalizada)",
    "crescimento_receita_5a_norm": "Cresc. Receita 5 anos (normalizada)",

    # Score e ranking
    "barsi_score": "Barsi Score",
    "barsi_rank": "Ranking Barsi",

    # (se no futuro voltar a ter análise por setor)
    "qtd_acoes": "Qtd. Ações",
    "dy_medio": "DY médio (%)",
    "roe_medio": "ROE médio (%)",
    "roic_medio": "ROIC médio (%)",
}


# ---------------------------------------------------------------------------
# Funções auxiliares de formatação
# ---------------------------------------------------------------------------


def _format_brl(value: float | int | None) -> str:
    """
    Formata valor numérico em R$ com separador de milhar.
    """
    if value is None:
        return "-"
    try:
        return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:  # noqa: BLE001
        return "-"


def _format_percent(value: float | int | None, *, scale_100: bool = False) -> str:
    """
    Formata percentuais com vírgula como separador decimal.

    Parameters
    ----------
    value:
        Valor numérico original.
    scale_100:
        Se True, assume que o valor está em [0, 1] e multiplica por 100.
    """
    if value is None:
        return "-"
    try:
        if scale_100:
            value = value * 100
        return f"{value:,.2f}%".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:  # noqa: BLE001
        return "-"


def _rename_columns_for_display(df: pd.DataFrame) -> pd.DataFrame:
    """
    Renomeia colunas técnicas para nomes mais amigáveis ao usuário final.
    """
    return df.rename(columns={k: v for k, v in COLUMN_LABELS.items() if k in df.columns})


def _format_number(value: float | int | None, *, decimals: int = 2) -> str:
    """
    Formata número genérico com separador brasileiro.
    """
    if value is None or pd.isna(value):
        return "-"
    try:
        numeric = float(value)
    except Exception:  # noqa: BLE001
        return "-"
    return (
        f"{numeric:,.{decimals}f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def _rename_for_display(df: pd.DataFrame) -> pd.DataFrame:
    """
    Renomeia colunas técnicas para nomes amigáveis utilizando COLUMN_LABELS.
    Usada nas telas de Ranking e Simulador.
    """
    cols_to_rename = {c: COLUMN_LABELS[c]
                      for c in df.columns if c in COLUMN_LABELS}
    return df.rename(columns=cols_to_rename)


# ---------------------------------------------------------------------------
# Carregamento e cache de dados
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner=True, ttl=60 * 15)
def load_data_cached() -> tuple[pd.DataFrame | None, dict | None]:
    """
    Faz o fetch dos dados do Fundamentus (modo soft), pré-processa e retorna.

    Retorna
    -------
    df_clean:
        DataFrame tratado pronto para uso no Barsi Score.
    metadata:
        Dicionário com metadados da requisição (ou None).
    """
    try:
        response = fetch_fundamentus_soft()
    except Exception as exc:  # noqa: BLE001
        st.error(f"Erro ao buscar dados do Fundamentus: {exc}")
        return None, None

    # Usa response.data (não existe response.df)
    if response is None or response.data is None or response.data.empty:
        st.error("Resposta vazia do Fundamentus.")
        return None, None

    try:
        df_clean = preprocess_fundamentus_dataframe(response.data)
    except DataPreprocessingError as exc:
        st.error(f"Erro ao pré-processar dados: {exc}")
        return None, response.meta if response is not None else None
    except Exception as exc:  # noqa: BLE001
        st.error(f"Erro inesperado ao pré-processar dados: {exc}")
        return None, response.meta if response is not None else None

    return df_clean, (response.meta if response is not None else None)


# ---------------------------------------------------------------------------
# Páginas do app
# ---------------------------------------------------------------------------


def render_dashboard_geral(df_scored: pd.DataFrame) -> None:
    """
    Renderiza a visão geral das ações, com tabela e gráficos principais.
    """
    st.subheader("📊 Dashboard Geral")

    st.markdown(
        """
        <p style="color: #666; font-size: 0.9rem;">
        Visão ampla dos principais indicadores fundamentalistas das empresas.
        Aqui você encontra os dados brutos tratados do Fundamentus, já convertidos
        para um formato limpo e padronizado para análise.
        </p>
        """,
        unsafe_allow_html=True,
    )

    # Ordem de colunas pensada para leitura de investidor
    cols_preferidas = [
        "barsi_rank",
        "ticker",
        "barsi_score",
        "preco",
        "dy",
        "p_vp",
        "roe",
        "roic",
        "margem_liquida",
        "margem_ebit",
        "liquidez_2m",
        "patrimonio_liquido",
        "divida_patrimonio",
        "crescimento_receita_5a",
    ]

    df_display = df_scored.copy()

    # Garante que todas as colunas existam antes de reordenar
    cols_existentes = [c for c in cols_preferidas if c in df_display.columns]
    outras_cols = [c for c in df_display.columns if c not in cols_existentes]
    df_display = df_display[cols_existentes + outras_cols]

    # Nomes amigáveis
    df_display = _rename_columns_for_display(df_display)

    # Formatação amigável da tabela (PT-BR)
    df_styled = df_display.style.format(
        {
            "Preço (R$)": _format_brl,
            "Liquidez 2M (R$)": _format_brl,
            "Dividend Yield (%)": lambda v: _format_percent(v, scale_100=True),
            "ROE (%)": lambda v: _format_percent(v, scale_100=True),
            "ROIC (%)": lambda v: _format_percent(v, scale_100=True),
            "Margem Líquida (%)": lambda v: _format_percent(v, scale_100=True),
            "Margem EBIT (%)": lambda v: _format_percent(v, scale_100=True),
            "Cresc. Receita 5 anos (%)": lambda v: _format_percent(v, scale_100=True),
        }
    )

    st.dataframe(df_styled, use_container_width=True, hide_index=True)

    st.markdown("---")

    # Gráfico DY x P/VP colorido pelo Barsi Score
    st.subheader("📈 DY x P/VP (colorido pelo Barsi Score)")

    if {"dy", "p_vp", "barsi_score"}.issubset(df_scored.columns):
        fig = px.scatter(
            df_scored,
            x="p_vp",
            y="dy",
            color="barsi_score",
            hover_data=["ticker"],
            labels={
                "p_vp": "P/VP",
                "dy": "Dividend Yield (%)",
                "barsi_score": "Barsi Score",
            },
            title="Relação DY x P/VP com destaque para o Barsi Score",
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info(
            "Colunas necessárias para o gráfico DY x P/VP não estão disponíveis."
        )


def render_ranking_barsi(df_scored: pd.DataFrame) -> None:
    """
    Renderiza a página de ranking das ações pelo Método Barsi.
    """
    st.subheader("🏆 Ranking Método Barsi")

    st.markdown(
        """
        <p style="color: #666; font-size: 0.9rem;">
        Classificação das empresas com base no Método Barsi, utilizando pesos
        ajustáveis para cada indicador fundamentalista. O score final permite
        identificar, de forma objetiva, quais ações se destacam em fundamentos.
        </p>
        """,
        unsafe_allow_html=True,
    )

    # Ranges gerais (antes dos filtros) – úteis para orientar o usuário
    dy_raw = df_scored["dy"].dropna() if "dy" in df_scored.columns else None
    roe_raw = df_scored["roe"].dropna() if "roe" in df_scored.columns else None
    score_raw = (
        df_scored["barsi_score"].dropna()
        if "barsi_score" in df_scored.columns
        else None
    )

    col_filt1, col_filt2, col_filt3 = st.columns(3)

    with col_filt1:
        min_dy = st.slider("DY mínimo (%)", 0.0, 15.0, 4.0, step=0.5)
    with col_filt2:
        min_roe = st.slider("ROE mínimo (%)", 0.0, 40.0, 10.0, step=1.0)
    with col_filt3:
        # Deixo um pouco mais baixo pra evitar “sumir tudo” por padrão
        min_score = st.slider("Barsi Score mínimo", 0.0, 1.0, 0.3, step=0.05)

    df_filt = df_scored.copy()

    # Filtros básicos de qualidade (lembrando: dy e roe em decimal [0, 1])
    if "dy" in df_filt.columns:
        df_filt = df_filt[df_filt["dy"].notna()]
        df_filt = df_filt[df_filt["dy"] >= (min_dy / 100.0)]

    if "roe" in df_filt.columns:
        df_filt = df_filt[df_filt["roe"].notna()]
        df_filt = df_filt[df_filt["roe"] >= (min_roe / 100.0)]

    if "barsi_score" in df_filt.columns:
        df_filt = df_filt[df_filt["barsi_score"] >= min_score]

    if df_filt.empty:
        st.warning("Nenhuma ação encontrada com os filtros atuais.")

        # Mostra intervalos reais pra ajudar a ajustar os sliders
        info_msg = []
        if dy_raw is not None and not dy_raw.empty:
            info_msg.append(
                f"- DY real varia de {dy_raw.min() * 100:.2f}% a {dy_raw.max() * 100:.2f}%"
            )
        if roe_raw is not None and not roe_raw.empty:
            info_msg.append(
                f"- ROE real varia de {roe_raw.min() * 100:.2f}% a {roe_raw.max() * 100:.2f}%"
            )
        if score_raw is not None and not score_raw.empty:
            info_msg.append(
                f"- Barsi Score varia de {score_raw.min():.2f} a {score_raw.max():.2f}"
            )

        if info_msg:
            st.caption(
                "Dica: ajuste os filtros com base nos intervalos reais dos dados:\n\n"
                + "\n".join(info_msg),
            )

        return

    # Ordenação: do maior Barsi Score para o menor
    if "barsi_score" in df_filt.columns:
        df_filt = df_filt.sort_values("barsi_score", ascending=False)

    cols_preferidas = [
        "barsi_rank",
        "ticker",
        "barsi_score",
        "preco",
        "dy",
        "p_vp",
        "roe",
        "roic",
        "margem_liquida",
        "divida_patrimonio",
    ]
    cols_existentes = [c for c in cols_preferidas if c in df_filt.columns]

    df_display = df_filt[cols_existentes].copy()
    df_display = _rename_for_display(df_display)

    df_styled = df_display.style.format(
        {
            "Preço (R$)": _format_brl,
            "Dividend Yield (%)": lambda v: _format_percent(
                v,
                scale_100=True,
            ),  # v em decimal => *100 para exibir
            "ROE (%)": lambda v: _format_percent(v, scale_100=True),
            "ROIC (%)": lambda v: _format_percent(v, scale_100=True),
            "Margem Líquida (%)": lambda v: _format_percent(v, scale_100=True),
            "Dívida / Patrimônio": lambda v: _format_number(v, decimals=2),
            "Barsi Score": lambda v: _format_number(v, decimals=2),
        }
    )

    st.dataframe(df_styled, use_container_width=True, hide_index=True)

    # Gráfico de barras com o Barsi Score das principais ações filtradas
    st.subheader("Barsi Score das ações filtradas")

    df_top = df_filt.nlargest(20, "barsi_score")
    if not df_top.empty:
        fig_bar = px.bar(
            df_top.sort_values("barsi_score"),
            x="barsi_score",
            y="ticker",
            orientation="h",
            labels={"barsi_score": "Barsi Score", "ticker": "Ticker"},
            title="Top 20 ações pelo Barsi Score (após filtros)",
        )
        st.plotly_chart(
            fig_bar,
            use_container_width=True,
            key="ranking_barsi_bar",
        )
    else:
        st.info("Não há ações suficientes para montar o gráfico de ranking.")


def render_simulador(df: pd.DataFrame) -> None:
    """
    Renderiza o simulador de aportes mensais no estilo Método Barsi.
    Usa simulate_barsi_style, que retorna (df_sim, resumo).
    """
    st.subheader("📈 Simulador de Aportes – Estilo Barsi")

    st.markdown(
        """
        <p style="color: #666; font-size: 0.9rem;">
        Simule aportes mensais considerando dividendos reinvestidos, usando o
        Dividend Yield atual como referência. O objetivo é visualizar o efeito
        dos ju
        </p>
        """,
        unsafe_allow_html=True,
    )

    tickers = sorted(df["ticker"].unique().tolist())
    ticker = st.selectbox("Selecione a ação", tickers)

    aporte = st.number_input(
        "Aporte mensal (R$)",
        min_value=100.0,
        value=500.0,
        step=50.0,
    )
    anos = st.slider("Período (anos)", 1, 30, 10)
    crescimento_anual = st.slider(
        "Crescimento anual do preço (%)",
        0.0,
        20.0,
        5.0,
        step=0.5,
    )

    if st.button("Simular"):
        params = SimulationParams(
            ticker=ticker,  # pyright: ignore[reportArgumentType]
            aporte_mensal=float(aporte),
            anos=int(anos),
            crescimento_preco_anual=float(crescimento_anual) / 100.0,
            dy_anual_override=None,
        )

        try:
            # simulate_barsi_style retorna (df_sim, resumo)
            df_sim, resumo = simulate_barsi_style(df, params)
        except SimulationError as exc:
            st.error(f"Erro na simulação: {exc}")
            return
        except Exception as exc:  # noqa: BLE001
            st.error(f"Erro inesperado na simulação: {exc}")
            return

        st.success("Simulação concluída!")

        # ------------------------------------------------------------------
        # Resumo em formato amigável (cards / métricas)
        # ------------------------------------------------------------------
        st.markdown("### 📊 Resumo da simulação")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Ticker", resumo.get("ticker", "-"))
        with col2:
            st.metric("Período", f'{resumo.get("meses", anos * 12)} meses')
        with col3:
            st.metric(
                "Preço final estimado",
                _format_brl(resumo.get("preco_final")),
            )

        col4, col5, col6 = st.columns(3)
        with col4:
            st.metric(
                "Total aportado",
                _format_brl(resumo.get("total_aportado")),
            )
        with col5:
            st.metric(
                "Valor final da carteira",
                _format_brl(resumo.get("valor_final_carteira")),
            )
        with col6:
            st.metric(
                "Quantidade de cotas",
                _format_number(resumo.get("qtd_cotas_final"), decimals=2),
            )

        st.caption(
            "Valores estimados com base nos parâmetros informados. "
            "Este simulador é apenas educacional e não constitui recomendação "
            "de investimento."
        )

        # ------------------------------------------------------------------
        # Gráfico de evolução da carteira x total aportado
        # ------------------------------------------------------------------
        st.subheader("📈 Evolução da carteira x aportes")

        if {"mes", "valor_carteira", "total_aportado"}.issubset(df_sim.columns):
            fig_sim = px.line(
                df_sim,
                x="mes",
                y=["valor_carteira", "total_aportado"],
                labels={"value": "R$", "mes": "Mês"},
            )
            fig_sim.update_layout(height=500)
            st.plotly_chart(
                fig_sim,
                use_container_width=True,
                key="simulador_evolucao_carteira",
            )
        else:
            st.info("Não há dados suficientes para construir o gráfico da simulação.")

        # ------------------------------------------------------------------
        # Tabela enxuta com os últimos 12 meses da simulação
        # ------------------------------------------------------------------
        st.markdown("### 🔍 Últimos 12 meses da simulação")

        df_last = df_sim.copy()
        df_last = _rename_for_display(df_last)
        df_last = df_last.tail(12)

        df_last_styled = df_last.style.format(
            {
                "Preço (R$)": _format_brl,
                "Valor da Carteira (R$)": _format_brl,
                "Total Aportado (R$)": _format_brl,
                "Aporte Mensal (R$)": _format_brl,
                "Quantidade de Cotas": lambda v: _format_number(
                    v,
                    decimals=2,
                ),
            }  # pyright: ignore[reportArgumentType]
        )

        st.dataframe(df_last_styled, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# Exportação de dados
# ---------------------------------------------------------------------------


def render_exportacao(df_scored: pd.DataFrame) -> None:
    """
    Renderiza a página de exportação de dados (CSV e Excel).
    """
    st.subheader("📤 Exportação de Dados")

    st.markdown(
        """
        Aqui você pode baixar a **tabela completa já processada pela aplicação**.

        O arquivo gerado contém:

        - Uma linha para **cada ação** retornada do Fundamentus após os filtros mínimos
          (como liquidez em 2 meses).
        - Os **indicadores fundamentais brutos**, por exemplo:
          - `ticker`, `preco`, `p_l`, `p_vp`
          - `dy`, `roe`, `roic`
          - `margem_liquida`, `margem_ebit`
          - `liquidez_2m`, `patrimonio_liquido`, `divida_patrimonio`,
            `crescimento_receita_5a`
        - As **colunas normalizadas** usadas no cálculo do score:
          - `dy_norm`, `p_vp_norm`, `roe_norm`, `roic_norm`,
            `margem_liquida_norm`, `divida_patrimonio_norm`,
            `crescimento_receita_5a_norm`
        - O **Barsi Score final** (`barsi_score`) e o **ranking** (`barsi_rank`).

        > Obs.: Os nomes das colunas no arquivo são os nomes **técnicos**
        > (em inglês/snake_case), para facilitar uso em Python, Excel, SQL etc.
        """,
    )

    st.markdown("### 🔎 Prévia dos dados a serem exportados")
    st.dataframe(
        df_scored.head(20),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("### 📥 Baixar arquivos")

    # CSV simples
    csv_bytes = df_scored.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Baixar CSV",
        data=csv_bytes,
        file_name="acoes_barsi.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # Excel (se ambiente permitir)
    try:
        buffer = io.BytesIO()
        df_scored.to_excel(buffer, index=False)
        buffer.seek(0)
        st.download_button(
            "⬇️ Baixar Excel",
            data=buffer,
            file_name="acoes_barsi.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True,
        )
    except Exception as exc:  # noqa: BLE001
        st.warning(
            f"Não foi possível gerar arquivo Excel neste ambiente: {exc}")


# ---------------------------------------------------------------------------
# Função principal da página (usada pelo app.py)
# ---------------------------------------------------------------------------


def render_main_page(
    page: Literal["dashboard", "ranking", "simulador", "exportacao"],
    weights: BarsiWeights,
) -> None:
    """
    Renderiza a página selecionada com base no parâmetro.

    Parameters
    ----------
    page:
        Uma das opções: 'dashboard', 'ranking', 'simulador', 'exportacao'.
    weights:
        Pesos dinâmicos do Barsi Score, vindos da sidebar.
    """
    # Esconde toolbar padrão das tabelas (Download as CSV)
    st.markdown(
        """
        <style>
        [data-testid="stElementToolbar"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    df_clean, response = load_data_cached()

    if df_clean is None or df_clean.empty:
        st.error(
            "Não foi possível carregar os dados do Fundamentus neste momento. "
            "Tente novamente mais tarde."
        )
        return

    # Aplica o cálculo do Barsi Score com os pesos atuais
    try:
        df_scored = calculate_barsi_score(df_clean, weights)
    except ScoringError as exc:
        st.error(f"Erro ao calcular Barsi Score: {exc}")
        return
    except Exception as exc:  # noqa: BLE001
        st.error(f"Erro inesperado ao calcular Barsi Score: {exc}")
        return

    # Roteamento simples entre as páginas
    if page == "dashboard":
        render_dashboard_geral(df_scored)
    elif page == "ranking":
        render_ranking_barsi(df_scored)
    elif page == "simulador":
        # simulador só precisa de df_clean/df_scored para preço e DY
        render_simulador(df_scored)
    elif page == "exportacao":
        render_exportacao(df_scored)
    else:
        st.error("Página desconhecida.")
