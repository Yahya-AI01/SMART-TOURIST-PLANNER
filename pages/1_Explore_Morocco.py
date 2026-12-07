# pages/1_Explore_Morocco.py
from pathlib import Path
import streamlit as st

from core.data_loader import safe_read_csv
from core.ui import setup, header, section, rank_card, footer
from visualization.map import show_map

setup("Explorer le Maroc")
header(
    "Explorer le Maroc",
    "Les villes, les routes et les attractions utilisées par les algorithmes du projet.",
    kicker="Données",
)

# --- Chargement ---
cities = safe_read_csv(Path("data/processed/cities_enriched.csv"))
routes = safe_read_csv(Path("data/processed/routes_enriched.csv"))
attractions = safe_read_csv(Path("data/processed/attractions_enriched.csv"))

if cities is None:
    st.warning("Le fichier `cities_enriched.csv` est absent ou vide.")
    st.stop()

# --- Chiffres clés ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Villes", len(cities))
c2.metric("Routes", len(routes) if routes is not None else "N/A")
c3.metric("Attractions", len(attractions) if attractions is not None else "N/A")
c4.metric("Régions", cities["region"].nunique() if "region" in cities.columns else "N/A")

st.divider()

# --- Recherche ---
section("Rechercher une ville")
search_term = st.text_input("Nom de la ville", "", placeholder="Par exemple : Marrakech, Casablanca")

if search_term:
    filtered = cities[cities["name"].str.contains(search_term, case=False, na=False)]
else:
    filtered = cities

if filtered.empty:
    st.warning(f"Aucune ville ne correspond à « {search_term} ».")
else:
    st.caption(f"{len(filtered)} ville(s) trouvée(s).")

st.divider()

# --- Carte et fiches ---
section("Carte des villes")
col_map, col_info = st.columns([2, 1])

with col_map:
    try:
        show_map(filtered)
    except Exception as e:
        st.error(f"La carte n'a pas pu s'afficher : {e}")

with col_info:
    st.markdown("#### Fiches des villes")
    for _, row in filtered.iterrows():
        city_name = row.get("name", row.get("city_id", "?"))
        with st.expander(str(city_name)):
            st.write(f"**Identifiant :** {row.get('city_id', 'N/A')}")
            if "latitude" in row and "longitude" in row:
                st.write(f"**Coordonnées :** {row['latitude']:.4f}, {row['longitude']:.4f}")
            if "population" in row:
                st.write(f"**Population :** {row['population']}")
            if "region" in row:
                st.write(f"**Région :** {row['region']}")

st.divider()

# --- Tableau ---
section("Tableau des villes", "Toutes les informations disponibles pour chaque ville.")
wanted = ["city_id", "name", "region", "population", "latitude", "longitude", "altitude"]
display_cols = [c for c in cities.columns if c in wanted]
st.dataframe(
    filtered[display_cols] if display_cols else filtered,
    use_container_width=True,
    hide_index=True,
)

st.divider()

# --- Classement ---
section("Les villes les plus riches en attractions", "Classement selon le nombre d'attractions enregistrées.")

if attractions is None or "city_id" not in attractions.columns:
    st.info("Les attractions par ville ne sont pas disponibles.")
else:
    top = (
        attractions.groupby("city_id").size().reset_index(name="nb")
        .sort_values("nb", ascending=False).head(5)
        .merge(cities[["city_id", "name"]], on="city_id", how="left")
    )
    if top.empty:
        st.info("Aucune attraction à afficher.")
    else:
        cols = st.columns(len(top))
        for i, (_, row) in enumerate(top.iterrows()):
            with cols[i]:
                rank_card(i + 1, row.get("name", "N/A"), f"{row['nb']} attractions")

footer(
    "Source : OpenStreetMap (Nominatim). Les coordonnées sont réelles mais n'ont pas été "
    "vérifiées une par une."
)
