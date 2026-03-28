# 📊 Análise de Mercado para Clínicas de Diagnóstico e Ressonância no Brasil

Projeto de análise de dados com foco em identificar os melhores municípios brasileiros para abertura de clínicas de diagnóstico e ressonância magnética, utilizando dados públicos e técnicas de análise exploratória e modelagem.

---

## 🎯 Problema de Negócio

Abrir uma clínica de saúde envolve decisões estratégicas importantes, principalmente relacionadas a:

- Demanda (população)
- Crescimento econômico (PIB)
- Concorrência local

Diante disso, o objetivo deste projeto é responder:

> **Em quais municípios brasileiros vale mais a pena abrir uma clínica de diagnóstico ou ressonância?**

---

## 📂 Fontes de Dados

Os dados utilizados são públicos e oficiais:

- 🏛 Receita Federal  
  - Base de CNPJ  
  - CNAE (Classificação Nacional de Atividades Econômicas)

- 📊 IBGE  
  - PIB municipal (2010–2023)  
  - População dos municípios  

---

## ⚙️ Tecnologias Utilizadas

- Python  
- Pandas  
- Plotly  
- Streamlit  
- Jupyter Notebook  

---

## 🧠 Metodologia

O projeto foi desenvolvido em etapas:

### 1. Coleta de Dados
- Download de dados da Receita Federal (+15GB)
- Extração de dados do IBGE

### 2. Limpeza e Tratamento
- Padronização de colunas
- Tratamento de inconsistências
- Consolidação das bases

### 3. Integração dos Dados
- Uso do código de município como chave
- Conversão de código TOM → código IBGE

### 4. Feature Engineering
Criação de métricas importantes:

- Crescimento do PIB
- CAGR (Compound Annual Growth Rate)
- Concorrência por município

### 5. Modelagem do Score
Criação de um indicador de atratividade

---

## 📈 Fórmula do Score

```math
CAGR = \left( \frac{PIB_{2023}}{PIB_{2010}} \right)^{\frac{1}{13}} - 1
