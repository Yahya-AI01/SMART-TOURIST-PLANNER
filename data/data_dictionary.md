# Dictionnaire des données
- `cities.csv` : city_id, name, latitude, longitude, références OSM.
- `attractions.csv` : attraction_id, city_id, name, category, latitude, longitude, source.
- `routes.csv` : origin, destination, distance_km, duration_min, mode, source.
Les routes sont calculées via OSRM (profil driving). Les coûts d'hébergement et de transport ne sont pas inclus.
