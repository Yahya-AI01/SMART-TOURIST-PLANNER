# core/data_filter.py
"""
Filtre les attractions pour ne garder que les catégories
réellement touristiques (culture, nature, monument, etc.).
"""

import pandas as pd

# Catégories considérées comme touristiques
TOURIST_CATEGORIES = {
    "museum", "attraction", "monument", "archaeological_site",
    "castle", "viewpoint", "zoo", "theme_park", "gallery",
    "ruins", "city_gate", "tomb", "memorial", "artwork",
    "picnic_site", "information",
}

# Catégories à exclure (hébergement, infrastructure, bruit OSM)
EXCLUDED_CATEGORIES = {
    "hotel", "guest_house", "hostel", "motel", "apartment",
    "chalet", "cannon", "anchor", "vehicle", "machine",
    "industrial", "locomotive", "ship", "yes", "lavoir",
}


def filter_attractions(df):
    """
    Nettoie le DataFrame attractions.csv :
    - garde uniquement les catégories touristiques
    - supprime les lieux sans nom
    - supprime les doublons de nom dans une même ville
    """
    if df is None or df.empty:
        return df
    if not {"category", "name"}.issubset(df.columns):
        return df.iloc[0:0].copy()

    # 1. Filtrer les catégories
    df = df[df["category"].isin(TOURIST_CATEGORIES)]

    # 2. Supprimer les lieux non nommés
    df = df[~df["name"].str.contains("Unnamed", case=False, na=False)]

    # 3. Supprimer les doublons (même ville + même nom)
    duplicate_columns = [column for column in ("city_id", "name") if column in df.columns]
    df = df.drop_duplicates(subset=duplicate_columns)

    # 4. Réinitialiser l'index
    return df.reset_index(drop=True)
