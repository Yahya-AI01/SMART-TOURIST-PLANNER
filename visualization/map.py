# visualization/map.py
import folium
import streamlit as st
from streamlit_folium import st_folium

def show_map(cities_df, center=(31.79, -7.09), zoom=5):
    """Affiche une carte Folium des villes (gère lat/lon ou latitude/longitude)."""
    
    # Détection automatique des noms de colonnes
    lat_col = "lat" if "lat" in cities_df.columns else "latitude"
    lon_col = "lon" if "lon" in cities_df.columns else "longitude"
    name_col = "name" if "name" in cities_df.columns else "city_id"

    m = folium.Map(location=center, zoom_start=zoom, tiles="OpenStreetMap")

    for _, row in cities_df.iterrows():
        lat = row.get(lat_col)
        lon = row.get(lon_col)
        if lat is None or lon is None:
            continue
        folium.Marker(
            location=[float(lat), float(lon)],
            popup=str(row.get(name_col, "?")),
            icon=folium.Icon(color="red", icon="info-sign"),
        ).add_to(m)

    st_folium(m, width=None, height=500)