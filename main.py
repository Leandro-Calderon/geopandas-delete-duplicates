import geopandas as gpd
import os
import json

def eliminar_duplicados_fonavi(archivo_entrada, archivo_salida):
    print("--- 🧹 INICIANDO LIMPIEZA DE GEOJSON ---")
    
    # 1. Validación de archivo
    if not os.path.exists(archivo_entrada):
        print(f"❌ Error: No encuentro el archivo '{archivo_entrada}'")
        return

    # 2. Carga con Geopandas
    print(f"📂 Cargando {archivo_entrada}...")
    try:
        # Intentamos usar pyogrio para velocidad, si falla usamos fiona (default)
        gdf = gpd.read_file(archivo_entrada, engine="pyogrio")
    except:
        gdf = gpd.read_file(archivo_entrada)
    
    total_original = len(gdf)
    print(f"📊 Registros totales encontrados: {total_original}")

    # 3. DETECTAR DUPLICADOS (Para mostrar qué se va a borrar)
    # Buscamos filas idénticas (keep='first' marca los duplicados excepto la primera aparición)
    duplicados = gdf[gdf.duplicated(keep='first')]

    if not duplicados.empty:
        print("\n🗑️  ELEMENTOS DUPLICADOS DETECTADOS (Se eliminarán):")
        print("-" * 50)
        # Mostramos solo las columnas relevantes para que sea legible
        # Si tus columnas tienen otros nombres, ajusta esta lista
        cols_a_mostrar = [c for c in ['tipo', 'nombre', 'plan'] if c in gdf.columns]
        print(duplicados[cols_a_mostrar].to_string(index=False))
        print("-" * 50)
    else:
        print("✅ No se encontraron duplicados para eliminar.")
        return

    # 4. ELIMINAR DUPLICADOS
    gdf_limpio = gdf.drop_duplicates()
    eliminados = total_original - len(gdf_limpio)
    print(f"\n📉 Se eliminaron {eliminados} registros en total.")

    # 5. GUARDAR SIN METADATOS EXTRA (crs, name)
    # Convertimos el GeoDataFrame a cadena JSON primero
    json_str = gdf_limpio.to_json()
    data = json.loads(json_str)

    # Limpiamos las claves que Geopandas agrega automáticamente y que no quieres
    data.pop('name', None)
    data.pop('crs', None)

    # Escribimos el archivo final limpio
    try:
        with open(archivo_salida, 'w', encoding='utf-8') as f:
            # indent=2 hace que el archivo sea legible visualmente (como el original)
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"✅ Archivo guardado PERFECTO en: {archivo_salida}")
    except Exception as e:
        print(f"❌ Error al guardar el archivo: {e}")

if __name__ == "__main__":
    INPUT = "fonavi.geojson" 
    OUTPUT = "fonavi_limpio.geojson"
    
    eliminar_duplicados_fonavi(INPUT, OUTPUT)
