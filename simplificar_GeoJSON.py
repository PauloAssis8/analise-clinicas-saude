from pathlib import Path
import geopandas as gpd

# arquivo original
arquivo_entrada = Path("mapas") / "municipios_2024.geojson"

# arquivo simplificado
arquivo_saida = Path("mapas") / "municipios_2024_simplificado.geojson"

print("Lendo GeoJSON original...")
gdf = gpd.read_file(arquivo_entrada)

print("Colunas encontradas:")
print(gdf.columns.tolist())

# garantir código como string
if "CD_MUN" in gdf.columns:
    gdf["CD_MUN"] = gdf["CD_MUN"].astype(str).str.strip()

# simplifica geometria
print("Simplificando geometria...")
gdf["geometry"] = gdf["geometry"].simplify(
    tolerance=0.01,
    preserve_topology=True
)

# salvar
print("Salvando GeoJSON simplificado...")
gdf.to_file(arquivo_saida, driver="GeoJSON")

print(f"Arquivo salvo em: {arquivo_saida}")