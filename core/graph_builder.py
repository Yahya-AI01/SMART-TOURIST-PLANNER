# core/graph_builder.py
import pandas as pd
import networkx as nx
from pathlib import Path
import math

DATA = Path("data/processed")

def _number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None

def load_cities(path=DATA / "cities_enriched.csv"):
    path = Path(path)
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

    cities_path = Path(cities_path)
    routes_path = Path(routes_path)
    if cities_path.exists():
        cities = pd.read_csv(cities_path)
        for _, row in cities.iterrows() if "city_id" in cities.columns else []:
            city_id = str(row["city_id"])
            lat = _number(row.get("latitude"))
            lon = _number(row.get("longitude"))
            if lat is None: lat = _number(row.get("lat"))
            if lon is None: lon = _number(row.get("lon"))
            graph.add_node(
                city_id,
                name=str(row.get("name", city_id)),
                lat=lat,
                lon=lon,
            )

    if routes_path.exists():
        routes = pd.read_csv(routes_path)
        required = {"origin", "destination", "distance_km", "duration_min"}
        for r in routes.itertuples(index=False) if required.issubset(routes.columns) else []:
            origin = str(r.origin)
            destination = str(r.destination)
            if origin.lower() in {"nan", "none", ""} or destination.lower() in {"nan", "none", ""}:
                continue
            if origin not in graph:
                graph.add_node(origin, name=origin)
            if destination not in graph:
                graph.add_node(destination, name=destination)
            distance = _number(getattr(r, "distance_km", None))
            duration = _number(getattr(r, "duration_min", None))
            selected_weight = _number(getattr(r, weight, None)) if hasattr(r, weight) else None
            if distance is None or duration is None or distance < 0 or duration < 0:
                continue
            graph.add_edge(
                origin,
                destination,
                distance_km=distance,
                duration_min=duration,
                weight=selected_weight if selected_weight is not None else (distance if weight == "distance_km" else duration),
            )
    return graph
