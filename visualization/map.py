# visualization/map.py
import math
import folium
import streamlit as st
from streamlit_folium import st_folium

def show_map(cities_df, center=(31.79, -7.09), zoom=5):
    """Affiche une carte Folium des villes (gère lat/lon ou latitude/longitude)."""
    
    # Détection automatique des noms de colonnes
    if cities_df is None or cities_df.empty:
        st.warning("Aucune ville à afficher.")
        return
    lat_col = "lat" if "lat" in cities_df.columns else "latitude"
    lon_col = "lon" if "lon" in cities_df.columns else "longitude"
    if lat_col not in cities_df.columns or lon_col not in cities_df.columns:
        st.warning("Les coordonnées GPS sont absentes.")
        return
    name_col = "name" if "name" in cities_df.columns else "city_id"

    m = folium.Map(location=center, zoom_start=zoom, tiles="OpenStreetMap")

    for _, row in cities_df.iterrows():
        lat = row.get(lat_col)
        lon = row.get(lon_col)
        try:
            lat, lon = float(lat), float(lon)
        except (TypeError, ValueError):
            continue
        if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
            continue
        folium.Marker(
            location=[lat, lon],
            popup=str(row.get(name_col, "?")),
            icon=folium.Icon(color="red", icon="info-sign"),
        ).add_to(m)

    st_folium(m, width=None, height=500)
