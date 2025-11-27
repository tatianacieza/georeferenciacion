import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

st.title("Visor de Coordenadas")
st.write("Sube tu archivo Excel o CSV para visualizar las ubicaciones en el mapa")

# SUBIR ARCHIVO
archivo = st.file_uploader("Selecciona un archivo", type=["xlsx", "csv"])

if archivo is not None:

    nombre = archivo.name.lower()

    # LEER ARCHIVO
    if nombre.endswith(".csv"):
        df = pd.read_csv(archivo, encoding="utf-8", dtype=str)
    else:
        df = pd.read_excel(archivo, dtype=str)

    # LIMPIAR NOMBRES DE COLUMNAS
    df.columns = (
        df.columns
        .str.replace('\ufeff', '')
        .str.replace('\xa0', ' ')
        .str.strip()
        .str.lower()
    )

    # CONVERTIR A NÚMEROS
    df["latitud"] = pd.to_numeric(df["latitud"], errors="coerce")
    df["longitud"] = pd.to_numeric(df["longitud"], errors="coerce")

    st.subheader("Datos cargados:")
    st.dataframe(df)

    # MOSTRAR CADA REGISTRO EN EXPANDER
    for i, row in df.iterrows():
        with st.expander(f"📍 {row['descripcion']}"):
            col1, col2 = st.columns([1, 2])

            with col1:
                st.write(f"**Latitud:** {row['latitud']}")
                st.write(f"**Longitud:** {row['longitud']}")

            with col2:
                # MAPA MEJORADO
                mapa = folium.Map(
                    location=[float(row["latitud"]), float(row["longitud"])],
                    zoom_start=18,
                    tiles="CartoDB Positron"
                )

                # MARCADOR
                folium.Marker(
                    location=[float(row["latitud"]), float(row["longitud"])],
                    popup=row["descripcion"],
                    tooltip="Ver ubicación"
                ).add_to(mapa)

                # CAPAS PROFESIONALES EXTRA
                folium.TileLayer(
                    tiles="https://{s}.google.com/vt/lyrs=s&x={x}&y={y}&z={z}",
                    attr="Google Satellite",
                    name="Google Satélite",
                    subdomains=['mt0','mt1','mt2','mt3'],
                ).add_to(mapa)

                folium.TileLayer(
                    tiles="https://{s}.google.com/vt/lyrs=y&x={x}&y={y}&z={z}",
                    attr="Google Hybrid",
                    name="Google Híbrido",
                    subdomains=['mt0','mt1','mt2','mt3'],
                ).add_to(mapa)

                folium.TileLayer(
                    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                    attr="Esri Satellite",
                    name="Esri Satélite",
                ).add_to(mapa)

                folium.LayerControl().add_to(mapa)

                st_folium(mapa, width=400, height=400)

else:
    st.info("⬆️ Sube un archivo para comenzar")
