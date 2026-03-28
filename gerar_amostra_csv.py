import pandas as pd
from pathlib import Path

# PASTAS 
pasta_estabele = Path("estabelecimentos")
pasta_cnae = Path("CNAES")
pasta_municipio = Path("Municipios")

# ARQUIVOS 
arquivo_estabele = list(pasta_estabele.glob("*ESTABELE*"))[0]
arquivo_cnae = list(pasta_cnae.glob("*CNAECSV*"))[0]
arquivo_municipio = list(pasta_municipio.glob("*MUNICCSV*"))[0]

# COLUNAS 
colunas_estabele = [
    "cnpj_basico","cnpj_ordem","cnpj_dv","identificador_matriz_filial",
    "nome_fantasia","situacao_cadastral","data_situacao_cadastral",
    "motivo_situacao_cadastral","nome_cidade_exterior","pais",
    "data_inicio_atividade","cnae_fiscal_principal","cnae_fiscal_secundaria",
    "tipo_logradouro","logradouro","numero","complemento","bairro","cep","uf",
    "codigo_municipio","ddd_1","telefone_1","ddd_2","telefone_2",
    "ddd_fax","fax","correio_eletronico","situacao_especial",
    "data_situacao_especial"
]

colunas_municipios = ["codigo_municipio", "nome_municipio"]
colunas_cnaes = ["cnae", "descricao_cnae"]

# LEITURA 

df_est = pd.read_csv(
    arquivo_estabele,
    sep=";",
    header=None,
    names=colunas_estabele,
    encoding="latin1",
    dtype=str,
    nrows=5
)

df_mun = pd.read_csv(
    arquivo_municipio,
    sep=";",
    header=None,
    names=colunas_municipios,
    encoding="latin1",
    dtype=str,
    nrows=5
)

df_cnae = pd.read_csv(
    arquivo_cnae,
    sep=";",
    header=None,
    names=colunas_cnaes,
    encoding="latin1",
    dtype=str,
    nrows=5
)

# SALVAR CSV 

df_est.to_csv("amostra_estabelecimentos.csv", index=False, encoding="utf-8-sig")
df_mun.to_csv("amostra_municipios.csv", index=False, encoding="utf-8-sig")
df_cnae.to_csv("amostra_cnaes.csv", index=False, encoding="utf-8-sig")

print("Arquivos criados com sucesso:")
print("- amostra_estabelecimentos.csv")
print("- amostra_municipios.csv")
print("- amostra_cnaes.csv")