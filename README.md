# 📈 Análise de Ações – Método Barsi

[![Python](https://img.shields.io/badge/Python-3.12.10-3776AB.svg?logo=python&logoColor=white)]()
[![Streamlit](https://img.shields.io/badge/Streamlit-1.51.0-FF4B4B.svg?logo=streamlit&logoColor=white)]()
[![Poetry](https://img.shields.io/badge/Poetry-2.1.4-60A5FA.svg?logo=poetry&logoColor=white)]()
[![Status](https://img.shields.io/badge/Status-Ativo-brightgreen.svg)]()
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)]()

Aplicação web desenvolvida em **Python + Streamlit** para análise fundamentalista de ações da B3 utilizando os princípios do **Método Barsi**.  
O projeto coleta dados diretamente do **Fundamentus**, realiza pré-processamento, calcula o **Barsi Score**, exibe rankings, gráficos e permite simulação de aportes.

> ⚠️ **Aviso Legal:** Este projeto é exclusivamente educacional.  
> Não constitui recomendação de investimento.

---

## 📚 Sumário

- [✨ Visão Geral](#-visão-geral)
- [🚀 Demonstração](#-demonstração)
- [🛠 Funcionalidades](#-funcionalidades)
- [📊 Capturas de Tela](#-capturas-de-tela)
- [🏗 Arquitetura](#-arquitetura)
- [🔧 Tecnologias](#-tecnologias)
- [📦 Instalação](#-instalação)
- [▶️ Como Executar](#️-como-executar)
- [🧪 Testes](#-testes)
- [📁 Estrutura de Pastas](#-estrutura-de-pastas)
- [🛣 Roadmap](#-roadmap)
- [🤝 Contribuição](#-contribuição)
- [👤 Autor](#-autor)
- [⭐ Apoie o Projeto](#-apoie-o-projeto)

---

## ✨ Visão Geral

O objetivo é fornecer uma ferramenta clara e poderosa para analisar empresas com foco em fundamentos:

- Dados do Fundamentus tratados e padronizados  
- Indicadores normalizados  
- Sistema de pontuação **Barsi Score** configurável  
- Ranking inteligente e filtrável  
- Simulação realista de aportes  
- Interface simplificada e profissional  

Ideal como ferramenta de estudo, portfólio e demonstração profissional.

---

## 🚀 Demonstração

> Se publicado no Streamlit Cloud, adicione aqui:

```text
https://acoes-barsi.streamlit.app/
```

---

## 🛠 Funcionalidades

### 📊 Dashboard Geral

- Tabela completa com indicadores fundamentalistas
- Formatação PT-BR (R$, %, separador de milhar)
- Gráfico DY × P/VP colorido pelo Barsi Score

### 🏆 Ranking Método Barsi

- Filtros por Dividend Yield, ROE e Score mínimo
- Gráfico Top 20 por score
- Ranking recalculado dinamicamente conforme os pesos

### 📈 Simulador de Aportes

- Aportes mensais configuráveis
- Crescimento anual da ação
- Reinvestimento de dividendos
- Evolução da carteira ao longo do tempo

### 📤 Exportação

- CSV e Excel com dados tratados
- Prévia dos dados antes do download

---

## 📊 Capturas de Tela

> Adicione prints aqui quando quiser (ex.: `docs/img/dashboard.png`):

```text
docs/img/dashboard.png
docs/img/ranking.png
docs/img/simulador.png
```

---

## 🏗 Arquitetura

A arquitetura segue boas práticas de separação de camadas:

- `core/` → lógica de negócio (score, filtros, indicadores, simulação)  
- `data/` → scraping e integração externa  
- `app/` → interface Streamlit  
- `utils/` → exceções e auxiliares  
- `tests/` → cobertura automática com Pytest  
- `streamlit_app/` → ponto de entrada da aplicação  

---

## 🔧 Tecnologias

| Tecnologia   | Uso                         |
|-------------|------------------------------|
| Python 3.12 | Linguagem principal          |
| Streamlit   | Interface Web                |
| Poetry 2.1  | Ambiente e dependências      |
| Pandas      | Manipulação de dados         |
| Plotly      | Visualização interativa      |
| Requests    | Web scraping                 |
| Pytest      | Testes automatizados         |

---

## 📦 Instalação

```bash
git clone https://github.com/edsondeveza/acoes-barsi.git
cd acoes-barsi
poetry install
poetry env activate
```

---

## ▶️ Como Executar

```bash
poetry run streamlit run streamlit_app/app.py
```

---

## 🧪 Testes

```bash
poetry run pytest -v
```

---

## 📁 Estrutura de Pastas

```text
acoes_bars/
│
├── .env
├── pyproject.toml
├── README.md
│
├── streamlit_app/
│   └── app.py
│
├── src/
│   ├── app/
│   │   └── ui.py
│   ├── core/
│   │   ├── barsi_score.py
│   │   ├── filters.py
│   │   ├── indicators.py
│   │   ├── preprocessing.py
│   │   └── simulation.py
│   ├── data/
│   │   └── fundamentus_client.py
│   └── utils/
│       ├── helpers.py
│       └── exceptions.py
│
└── tests/
    ├── test_preprocessing.py
    ├── test_barsi_score.py
    ├── test_fundamentus_client.py
    ├── test_filters.py
    └── helpers_test.py
```

---

## 🛣 Roadmap

- [ ] Modo dark profissional  
- [ ] Gráfico radar de indicadores  
- [ ] Comparador de ações (A vs B)  
- [ ] Exportação para PDF  
- [ ] Histórico de preços via API B3  
- [ ] Clusterização de empresas semelhantes  
- [ ] Perfis de investidor salvos na nuvem  

---

## 🤝 Contribuição

1. Faça um fork do repositório  
2. Crie uma branch: `feature/minha-melhoria`  
3. Commit suas alterações  
4. Abra um Pull Request  

---

## 👤 Autor

**Edson Deveza**  
Analista de Suporte Técnico • Estudante de Dados
Apaixonado por Python, dados e tecnologia.

---

## ⭐ Apoie o Projeto

Se este repositório te ajudou, deixe uma **estrela** ⭐ no GitHub.  
Isso fortalece o projeto e incentiva melhorias futuras.
