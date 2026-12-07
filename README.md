# SMART TOURIST PLANNER — Maroc

## Installation Windows
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python data_processing/collect_osm_data.py
streamlit run app.py
```
Si PowerShell bloque l'activation :
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

## Données
Le script `data_processing/collect_osm_data.py` interroge Nominatim pour les
coordonnées, Overpass pour les attractions OpenStreetMap et OSRM pour les
distances/durées routières. Internet est nécessaire. Respectez les limites
d'utilisation des services publics.

Les statistiques touristiques officielles sont à récupérer sur :
https://www.data.gov.ma/data/fr/dataset/?groups=tourisme&tags=tourisme
Téléchargez les fichiers (souvent XLSX) et placez les originaux dans `data/raw/`.
Vérifiez l'année et les unités avant conversion.

## Lancer
`streamlit run app.py`

Les prix des hôtels et transports ne sont pas fournis par OSRM. Ne les traitez
pas comme des prix réels sans source. Les trajets OSRM utilisent le profil
routier driving et sont des estimations.
Attribution OSM : https://www.openstreetmap.org/copyright

Meski dar lina khedma 