"""Collecte les CSV géographiques réels via Nominatim, Overpass et OSRM.

Lancer depuis la racine : python data_processing/collect_osm_data.py
Ne pas lancer en boucle : respecter les politiques d'utilisation des APIs publiques.
"""
from pathlib import Path
import time, requests, pandas as pd

OUT=Path("data/processed"); OUT.mkdir(parents=True,exist_ok=True)
CITIES=["Casablanca","Rabat","Marrakech","Fes","Tangier","Agadir","Essaouira",
        "Ouarzazate","Meknes","Chefchaouen","Tetouan","El Jadida","Safi","Ifrane"]
HEADERS={"User-Agent":"SmartTouristPlannerStudentProject/1.0 (educational project)"}

def geocode(name):
    url="https://nominatim.openstreetmap.org/search"
    r=requests.get(url,params={"city":name,"country":"Morocco","format":"jsonv2","limit":1},
                   headers=HEADERS,timeout=30)
    r.raise_for_status(); data=r.json()
    if not data: return None
    x=data[0]
    return {"city_id":name.upper().replace(" ","_"),"name":name,
            "latitude":float(x["lat"]),"longitude":float(x["lon"]),
            "osm_type":x.get("osm_type"),"osm_id":x.get("osm_id")}

def collect_cities():
    rows=[]
    for name in CITIES:
        try:
            item=geocode(name)
            if item: rows.append(item)
            print("Ville traitée :",name)
        except requests.RequestException as e: print("Nominatim :",e)
        time.sleep(1.1)
    df=pd.DataFrame(rows); df.to_csv(OUT/"cities.csv",index=False); return df

def collect_attractions(cities):
    endpoint="https://overpass-api.de/api/interpreter"; rows=[]
    for city in cities.itertuples(index=False):
        q=f"""[out:json][timeout:60];
        (node(around:10000,{city.latitude},{city.longitude})[tourism];
         way(around:10000,{city.latitude},{city.longitude})[tourism];
         relation(around:10000,{city.latitude},{city.longitude})[tourism];
         node(around:10000,{city.latitude},{city.longitude})[historic];
         way(around:10000,{city.latitude},{city.longitude})[historic];);
        out center tags;"""
        try:
            r=requests.post(endpoint,data=q.encode(),headers=HEADERS,timeout=90); r.raise_for_status()
            for x in r.json().get("elements",[]):
                tags=x.get("tags",{}); center=x.get("center",{})
                lat=x.get("lat",center.get("lat")); lon=x.get("lon",center.get("lon"))
                if lat is None or lon is None: continue
                rows.append({"attraction_id":f'{x["type"]}_{x["id"]}',
                    "city_id":city.city_id,"city_name":city.name,
                    "name":tags.get("name","Unnamed OSM place"),
                    "category":tags.get("tourism",tags.get("historic","other")),
                    "latitude":lat,"longitude":lon,"source":"OpenStreetMap"})
            print("Attractions :",city.name)
        except requests.RequestException as e: print("Overpass :",e)
        time.sleep(2)
    df=pd.DataFrame(rows).drop_duplicates("attraction_id")
    df.to_csv(OUT/"attractions.csv",index=False); return df

def collect_routes(cities):
    coords=";".join(f"{x.longitude},{x.latitude}" for x in cities.itertuples(index=False))
    url="https://router.project-osrm.org/table/v1/driving/"+coords
    r=requests.get(url,params={"annotations":"distance,duration"},timeout=120)
    r.raise_for_status(); data=r.json()
    if data.get("code")!="Ok": raise RuntimeError(data)
    rows=[]; city_rows=list(cities.itertuples(index=False))
    for i,a in enumerate(city_rows):
        for j,b in enumerate(city_rows):
            if i==j: continue
            d=data["distances"][i][j]; t=data["durations"][i][j]
            if d is not None and t is not None:
                rows.append({"origin":a.city_id,"destination":b.city_id,
                    "distance_km":round(d/1000,2),"duration_min":round(t/60,1),
                    "mode":"driving","source":"OSRM / OpenStreetMap"})
    df=pd.DataFrame(rows); df.to_csv(OUT/"routes.csv",index=False); return df

if __name__=="__main__":
    print("Collecte des coordonnées...")
    cities=collect_cities()
    if cities.empty: raise SystemExit("Aucune ville trouvée. Vérifiez votre connexion.")
    print("Collecte des attractions...")
    collect_attractions(cities)
    print("Calcul des routes...")
    collect_routes(cities)
    print("CSV générés dans data/processed/")
