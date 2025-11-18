"""
Aplicação Streamlit principal do projeto Análise de Ações – Método Barsi.

Pensado para Python 3.12.10.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict

import streamlit as st

# Garante que a raiz do projeto (onde está a pasta src/) esteja no sys.path
ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.core.barsi_score import BarsiWeights  # noqa: E402
from src.app.ui import render_main_page  # noqa: E402


def get_preset_weights(profile: str) -> Dict[str, float]:
    """
    Retorna um dicionário de pesos padrão de acordo com o perfil escolhido.

    Perfis disponíveis:
    - "Padrão Barsi"
    - "Conservador (qualidade + perenidade)"
    - "Agressivo em crescimento"
    - "Focado em dividendos"
    """
    if profile == "Conservador (qualidade + perenidade)":
        return {
            "dy": 3.0,
            "p_vp": 2.0,
            "roe": 3.0,
            "roic": 3.0,
            "margem_liquida": 2.0,
            "crescimento": 0.5,
            "divida_patrimonio": 2.0,
        }
    if profile == "Agressivo em crescimento":
        return {
            "dy": 2.0,
            "p_vp": 1.5,
            "roe": 2.0,
            "roic": 2.0,
            "margem_liquida": 1.0,
            "crescimento": 4.0,
            "divida_patrimonio": 1.0,
        }
    if profile == "Focado em dividendos":
        return {
            "dy": 5.0,
            "p_vp": 2.0,
            "roe": 2.0,
            "roic": 2.0,
            "margem_liquida": 1.0,
            "crescimento": 0.5,
            "divida_patrimonio": 1.5,
        }

    # Padrão Barsi (default)
    return {
        "dy": 3.0,
        "p_vp": 2.0,
        "roe": 2.0,
        "roic": 2.0,
        "margem_liquida": 1.5,
        "crescimento": 1.5,
        "divida_patrimonio": 1.0,
    }


def ensure_slider_state(preset: Dict[str, float]) -> None:
    """
    Garante que os valores dos sliders existam em st.session_state.

    Se ainda não existirem (primeiro carregamento), inicializa com o preset.
    """
    defaults = {
        "peso_dy": preset["dy"],
        "peso_p_vp": preset["p_vp"],
        "peso_roe": preset["roe"],
        "peso_roic": preset["roic"],
        "peso_margem_liquida": preset["margem_liquida"],
        "peso_crescimento": preset["crescimento"],
        "peso_divida_patrimonio": preset["divida_patrimonio"],
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def apply_preset_to_sliders(preset: Dict[str, float]) -> None:
    """
    Atualiza os sliders de pesos com base no preset selecionado.
    """
    st.session_state.peso_dy = preset["dy"]
    st.session_state.peso_p_vp = preset["p_vp"]
    st.session_state.peso_roe = preset["roe"]
    st.session_state.peso_roic = preset["roic"]
    st.session_state.peso_margem_liquida = preset["margem_liquida"]
    st.session_state.peso_crescimento = preset["crescimento"]
    st.session_state.peso_divida_patrimonio = preset["divida_patrimonio"]


def main() -> None:
    """
    Função principal que inicializa e executa o app Streamlit.
    """
    st.set_page_config(
        page_title="Análise de Ações – Método Barsi",
        layout="wide",
    )

    st.title("Análise de Ações – Método Barsi")

    st.markdown(
        """
        <div style="
            margin-top: 4px;
            padding: 8px 12px;
            border-radius: 8px;
            background-color: rgba(240, 240, 240, 0.4);
            font-size: 0.85rem;
        ">
            Python 3.12.10 • Streamlit • Fundamentus • Método Barsi<br>
            <span style="color: #666;">
                ⚠️ Este projeto é apenas para fins educacionais e não constitui recomendação de investimento.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Navegação")
        page = st.radio(
            "Selecione a página:",
            options=[
                "Dashboard Geral",
                "Ranking Método Barsi",
                "Simulador de Aportes",
                "Exportação",
            ],
        )

        st.markdown("---")
        st.header("⚙️ Pesos do Barsi Score")

        profile = st.selectbox(
            "Perfil de pesos",
            options=[
                "Padrão Barsi",
                "Conservador (qualidade + perenidade)",
                "Agressivo em crescimento",
                "Focado em dividendos",
            ],
        )

        current_preset = get_preset_weights(profile)
        ensure_slider_state(current_preset)

        if st.button("Resetar pesos para o preset selecionado"):
            apply_preset_to_sliders(current_preset)
            st.success("Pesos resetados para o perfil selecionado.")

        dy = st.slider(
            "Peso DY",
            0.0,
            5.0,
            key="peso_dy",
        )
        p_vp = st.slider(
            "Peso P/VP",
            0.0,
            5.0,
            key="peso_p_vp",
        )
        roe = st.slider(
            "Peso ROE",
            0.0,
            5.0,
            key="peso_roe",
        )
        roic = st.slider(
            "Peso ROIC",
            0.0,
            5.0,
            key="peso_roic",
        )
        margem_liquida = st.slider(
            "Peso Margem Líquida",
            0.0,
            5.0,
            key="peso_margem_liquida",
        )
        crescimento = st.slider(
            "Peso Crescimento Receita (5 anos)",
            0.0,
            5.0,
            key="peso_crescimento",
        )
        divida_patrimonio = st.slider(
            "Peso Dívida/Patrimônio",
            0.0,
            5.0,
            key="peso_divida_patrimonio",
        )

        weights = BarsiWeights(
            dy=dy,
            p_vp=p_vp,
            roe=roe,
            roic=roic,
            margem_liquida=margem_liquida,
            crescimento=crescimento,
            divida_patrimonio=divida_patrimonio,
        )

        st.markdown("---")
        st.caption(
            "Dica: escolha um perfil, ajuste manualmente se quiser e clique em "
            "outras abas para ver o impacto nos resultados."
        )

    page_key = {
        "Dashboard Geral": "dashboard",
        "Ranking Método Barsi": "ranking",
        "Simulador de Aportes": "simulador",
        "Exportação": "exportacao",
    }[page]

    render_main_page(page_key, weights)  # pyright: ignore[reportArgumentType]


if __name__ == "__main__":
    main()
