# core/graph_builder.py
import pandas as pd
import networkx as nx
from pathlib import Path

DATA = Path("data/processed")

def load_cities(path=DATA / "cities_enriched.csv"):
    if not path.exists():
        return None
    return pd.read_csv(path)

def load_graph(
    routes_path=DATA / "routes_enriched.csv",
    cities_path=DATA / "cities_enriched.csv",
    directed=False,
    weight="distance_km",
):
    graph = nx.DiGraph() if directed else nx.Graph()

    if cities_path.exists():
        cities = pd.read_csv(cities_path)
        for _, row in cities.iterrows():
            city_id = str(row["city_id"])
            lat = row.get("latitude") or row.get("lat")
            lon = row.get("longitude") or row.get("lon")
            graph.add_node(
                city_id,
                name=str(row.get("name", city_id)),
                lat=float(lat) if lat is not None else None,
                lon=float(lon) if lon is not None else None,
            )

    if routes_path.exists():
        routes = pd.read_csv(routes_path)
        for r in routes.itertuples(index=False):
            origin = str(r.origin)
            destination = str(r.destination)
            if origin not in graph:
                graph.add_node(origin, name=origin)
            if destination not in graph:
                graph.add_node(destination, name=destination)
            graph.add_edge(
                origin,
                destination,
                distance_km=float(r.distance_km),
                duration_min=float(r.duration_min),
                weight=float(getattr(r, weight)),
            )
    return graph