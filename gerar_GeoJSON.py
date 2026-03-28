# preparar_geojson.py
from pathlib import Path
import geopandas as gpd

entrada = Path("mapas") / "BR_Municipios_2024" / "BR_Municipios_2024.shp"
saida = Path("mapas") / "municipios_2024.geojson"

gdf = gpd.read_file(entrada)

# normalmente o código IBGE do município vem em CD_MUN
colunas_essenciais = [c for c in ["CD_MUN", "NM_MUN", "SIGLA_UF", "geometry"] if c in gdf.columns]
gdf = gdf[colunas_essenciais].copy()

# garantir código como string
gdf["CD_MUN"] = gdf["CD_MUN"].astype(str).str.strip()

# salvar como GeoJSON
gdf.to_file(saida, driver="GeoJSON")

print(f"GeoJSON salvo em: {saida}")
print(gdf.head())
print(gdf.columns.tolist())