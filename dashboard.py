from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="Mapa de Oportunidade - Clínicas",
    page_icon="🗺️",
    layout="wide"
)

ARQUIVO_DADOS = Path("Final") / "dataset_final_4concorrencias.csv"
ARQUIVO_GEOJSON = Path("mapas") / "municipios_2024_simplificado.geojson"

#Dicionário das colunas
MAPA_COLUNAS = {
    "municipio": "Município",
    "uf": "UF",
    "codigo_ibge": "Código IBGE",
    "populacao": "População",
    "cagr_pct": "CAGR (%)",
    "conc_diagnostico": "Concorrência em Diagnóstico",
    "conc_ressonancia": "Concorrência em Ressonância",
    "conc_total_saude": "Concorrência Total em Saúde",
    "score_final": "Score Final",
    "pib_2023_bilhoes": "PIB (R$ bilhões)"
}

@st.cache_data
def carregar_dados(caminho: Path) -> pd.DataFrame:
    df = pd.read_csv(caminho)

    colunas_numericas = [
        "populacao", "pib_2010", "pib_2023", "crescimento",
        "cagr", "score", "score_final",
        "conc_hospital", "conc_clinica",
        "conc_diagnostico", "conc_ressonancia",
        "conc_total_saude"
    ]

    for col in colunas_numericas:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "codigo_ibge" in df.columns:
        df["codigo_ibge"] = df["codigo_ibge"].astype(str).str.strip()

    if "municipio" in df.columns:
        df["municipio"] = df["municipio"].astype(str).str.strip()

    if "uf" in df.columns:
        df["uf"] = df["uf"].astype(str).str.strip()

    # colunas auxiliares
    if "cagr" in df.columns:
        df["cagr_pct"] = df["cagr"] * 100

    if "crescimento" in df.columns:
        df["crescimento_pct"] = df["crescimento"] * 100

    if "pib_2023" in df.columns:
        df["pib_2023_bilhoes"] = df["pib_2023"] / 1_000_000

    return df

@st.cache_data
def carregar_geojson(caminho: Path) -> dict:
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)

df = carregar_dados(ARQUIVO_DADOS)
geojson = carregar_geojson(ARQUIVO_GEOJSON)

st.title("🗺️ Dashboard de Oportunidade para Clínicas")
st.caption("Mapa municipal com score final, crescimento econômico, população e concorrência em saúde.")


# SIDEBAR
st.sidebar.header("Filtros")

# REGIÕES DO BRASIL
REGIOES = {
    "Norte": ["AC", "AP", "AM", "PA", "RO", "RR", "TO"],
    "Nordeste": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "Centro-Oeste": ["DF", "GO", "MT", "MS"],
    "Sudeste": ["ES", "MG", "RJ", "SP"],
    "Sul": ["PR", "RS", "SC"]
}

OPCOES_REGIAO = ["Todas as Regiões"] + list(REGIOES.keys())

regioes_escolhidas = st.sidebar.multiselect(
    "Região",
    options=OPCOES_REGIAO,
    default=["Todas as Regiões"]
)

ufs = sorted(df["uf"].dropna().unique().tolist())


if "Todas as Regiões" in regioes_escolhidas:
    ufs_default = ufs

elif regioes_escolhidas:
    ufs_regiao = sorted({
        uf
        for regiao in regioes_escolhidas
        for uf in REGIOES[regiao]
    })
    ufs_default = [uf for uf in ufs if uf in ufs_regiao]

else:
    ufs_default = [] 

ufs_escolhidas = st.sidebar.multiselect(
    "UF",
    options=ufs,
    default=ufs_default
)
pop_min = int(df["populacao"].min())
pop_max = int(df["populacao"].max())
faixa_pop = st.sidebar.slider(
    "População dos Municípios",
    min_value=pop_min,
    max_value=pop_max,
    value=(50000, min(pop_max, 500000))
)

cagr_min = float(df["cagr_pct"].min())
cagr_max = float(df["cagr_pct"].max())
faixa_cagr = st.sidebar.slider(
    "Crescimento Econômico (CAGR)",
    min_value=float(round(cagr_min, 2)),
    max_value=float(round(cagr_max, 2)),
    value=(0.0, float(round(cagr_max, 2)))
)

conc_min = int(df["conc_total_saude"].min())
conc_max = int(df["conc_total_saude"].max())
faixa_conc = st.sidebar.slider(
    "Concorrência Total em Saúde",
    min_value=conc_min,
    max_value=conc_max,
    value=(0, min(conc_max, 2000))
)

METRICAS_VALIDAS = [
    "score_final",
    "cagr_pct",
    "populacao",
    "conc_total_saude",
    "conc_diagnostico",
    "conc_ressonancia",
    "pib_2023_bilhoes"
]

MAPA_METRICAS = {
    MAPA_COLUNAS[col]: col
    for col in METRICAS_VALIDAS
}

metrica_nome = st.sidebar.selectbox(
    "Métrica do Mapa",
    options=list(MAPA_METRICAS.keys()),
    index=0
)

metrica_mapa = MAPA_METRICAS[metrica_nome]

top_n = st.sidebar.selectbox("Filtrar Municípios Exibidos", [10, 20, 30, 50], index=1)


# FILTRO
if not ufs_escolhidas:
    df_f = df.iloc[0:0].copy()  
else:
    df_f = df[
        (df["uf"].isin(ufs_escolhidas)) &
        (df["populacao"].between(faixa_pop[0], faixa_pop[1])) &
        (df["cagr_pct"].between(faixa_cagr[0], faixa_cagr[1])) &
        (df["conc_total_saude"].between(faixa_conc[0], faixa_conc[1]))
    ].copy()

df_rank = df_f.sort_values("score_final", ascending=False)

if not ufs_escolhidas:
    st.warning("Selecione pelo menos uma região ou UF para visualizar os dados.")

# KPIs
k1, k2, k3, k4 = st.columns(4)

k1.metric("Municípios filtrados", len(df_f))
k2.metric("CAGR médio (%)", f"{df_f['cagr_pct'].mean():.2f}" if len(df_f) else "0.00")
k3.metric("População média", f"{df_f['populacao'].mean():,.0f}".replace(",", ".") if len(df_f) else "0")
k4.metric("Concorrência média", f"{df_f['conc_total_saude'].mean():,.0f}".replace(",", ".") if len(df_f) else "0")

st.divider()


# MAPA
st.subheader("Mapa Municipal Interativo")

df_f["score_hover"] = df_f["score_final"].apply(
    lambda x: f"{x*100:.0f}% ({x:.4f})"
)

fig_mapa = px.choropleth(
    df_f,
    geojson=geojson,
    locations="codigo_ibge",
    featureidkey="properties.CD_MUN",
    color=metrica_mapa,
    hover_name="municipio",
    hover_data={
        "uf": True,
        "codigo_ibge": True,
        "populacao": ":,.0f",
        "cagr_pct": ":.2f",
        "conc_total_saude": ":,.0f",
        "conc_diagnostico": ":,.0f",
        "conc_ressonancia": ":,.0f",
        "score_final": False,
        "score_hover": True
    },
    labels={
        **MAPA_COLUNAS,
        "score_hover": "Score Final"
    },
    color_continuous_scale="Greens"
)

fig_mapa.update_geos(
    fitbounds="locations",
    visible=False
)

fig_mapa.update_layout(
    margin={"r": 0, "t": 0, "l": 0, "b": 0},
    height=500
)

st.plotly_chart(
    fig_mapa,
    use_container_width=True,
    config={"scrollZoom": False}
)
st.markdown("""
<style>
.small-text {
    font-size: 12px !important;
    line-height: 1.2 !important;
}

.small-text p {
    margin: 4px 0 !important;
}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="small-text">

<b>Legenda:</b>

<p style="color:#2ca02c;">• <b>Score Final:</b> indicador composto que mede a atratividade do município para investimento em clínicas, considerando crescimento econômico, população e concorrência.</p>

<p style="color:#2ca02c;">• <b>CAGR (%):</b> taxa média de crescimento anual do PIB no período analisado (2010 a 2023). Indica o potencial de crescimento econômico da região.</p>

<p style="color:#2ca02c;">• <b>População:</b> número total de habitantes do município. Representa o tamanho do mercado consumidor.</p>

<p style="color:#2ca02c;">• <b>Concorrência Total em Saúde:</b> total de estabelecimentos de saúde no município. Indica o nível de saturação do mercado.</p>

<p style="color:#2ca02c;">• <b>Concorrência em Diagnóstico:</b> quantidade de clínicas e serviços de diagnóstico. Importante para avaliar competição direta.</p>

<p style="color:#2ca02c;">• <b>Concorrência em Ressonância:</b> número de estabelecimentos com foco em ressonância magnética.</p>

<p style="color:#2ca02c;">• <b>PIB (R$ bilhões):</b> tamanho da economia do município, indicando capacidade de consumo e desenvolvimento econômico.</p>

</div>
""", unsafe_allow_html=True)
st.divider()
# RANKING + GRÁFICOS
col1, col2 = st.columns(2)

with col1:
    st.subheader("Top municípios")
    df_rank["score_formatado"] = df_rank["score_final"].apply(
    lambda x: f"{x*100:.0f}% ({x:.4f})"
)
    st.dataframe(
    df_rank[[
        "municipio", "uf",
        "populacao", "cagr_pct",
        "conc_diagnostico", "conc_ressonancia",
        "score_formatado"
    ]]
    .rename(columns={
        **MAPA_COLUNAS,
        "score_formatado": "Score Final"
    })
    .head(top_n),
    use_container_width=True,
    hide_index=True
)
    

# COLUNA FORMATADA (SCORE)
df_rank["score_hover"] = df_rank["score_final"].apply(
    lambda x: f"{x*100:.0f}% ({x:.6f})"
)

# SCATTER
px.defaults.color_discrete_sequence = px.colors.sequential.Greens[2:]

with col2:
    st.subheader("CAGR x Concorrência Diagnóstica")
    
    fig_scatter = px.scatter(
        df_rank,
        x="conc_diagnostico",
        y="cagr_pct",
        size="populacao",
        color="score_final",
        color_continuous_scale=px.colors.sequential.Greens[2:],
        hover_name="municipio",
        hover_data={
            "score_final": False,
            "score_hover": True,
            "populacao": ":,.0f",
            "conc_ressonancia": ":,.0f"
        },
        labels={
            **MAPA_COLUNAS,
            "score_hover": "Score Final"
        },
        render_mode="svg"
    )

    st.plotly_chart(
        fig_scatter,
        use_container_width=True,
        config={"scrollZoom": False}
    )

# BAR CHART
st.subheader("Top Municípios por Score Final")

fig_bar = px.bar(
    df_rank.head(top_n),
    x ="score_final",
    y ="municipio",
    color="score_final",
    color_continuous_scale=px.colors.sequential.Greens[2:],
    orientation = "h",
    hover_name = "municipio",
    hover_data ={
        "score_final": False,
        "score_hover": True,
        "uf": True
    },
    labels={
        **MAPA_COLUNAS,
        "score_hover": "Score Final"
    }
)

fig_bar.update_layout(
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(
    fig_bar,
    use_container_width=True,
    config={"scrollZoom": False}
)

# DOWNLOAD
st.subheader("Exportar recorte filtrado")
csv = df_rank.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Baixar CSV filtrado",
    data=csv,
    file_name="ranking_filtrado_dashboard.csv",
    mime="text/csv"
)