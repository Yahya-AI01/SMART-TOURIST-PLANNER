# visualization/charts.py
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import folium
import streamlit as st
from streamlit_folium import st_folium
import math
from functools import lru_cache
import requests

# --- PALETTE MOROCCAN MODERN ---
COLORS = {
    "primary": "#E67E22",    # Orange marocain
    "secondary": "#2E86AB",  # Bleu profond
    "success": "#27AE60",    # Vert
    "danger": "#E74C3C",     # Rouge
    "warning": "#F39C12",    # Jaune
    "purple": "#8E44AD",     # Violet
    "dark": "#2C3E50",       # Gris foncé
}

MEMBER_COLORS = {
    "BFS": COLORS["primary"],
    "DFS": COLORS["purple"],
    "UCS": COLORS["success"],
    "A*": COLORS["danger"],
    "Greedy": COLORS["warning"],
    "IDA*": "#A04000",
    "Hill Climbing": COLORS["secondary"],
    "Stochastic HC": COLORS["success"],
    "Beam Search": COLORS["warning"],
    "SA": COLORS["danger"],
    "GA": COLORS["purple"],
    "PSO": COLORS["primary"],
}

# --- GRAPHIQUES STANDARD ---
def plot_benchmark_bars(results):
    names = [r["Algorithme"] for r in results]
    times = [r["Temps (ms)"] for r in results]
    colors = [MEMBER_COLORS.get(n, COLORS["secondary"]) for n in names]
    fig = go.Figure(data=[go.Bar(x=names, y=times, marker_color=colors)])
    fig.update_layout(title="Temps d'exécution par algorithme", height=400,
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig

def plot_3d_benchmark(results):
    valid = [r for r in results if r.get("Temps (ms)", 0) > 0]
    if not valid: return None
    df = pd.DataFrame(valid)
    fig = px.scatter_3d(
        df, x='Temps (ms)', y='Nœuds explorés', z='Coût',
        color='Algorithme', symbol='Algorithme',
        color_discrete_map=MEMBER_COLORS,
        title="Performance 3D des algorithmes"
    )
    fig.update_layout(margin=dict(l=0, r=0, b=0, t=30), height=500)
    return fig

def plot_member1_search_space(results):
    names = [r["Algorithme"] for r in results]
    nodes = [r["Nœuds explorés"] for r in results]
    costs = [r["Coût"] for r in results]
    fig = go.Figure(data=[
        go.Bar(name='Nœuds explorés', x=names, y=nodes, marker_color=COLORS["primary"]),
        go.Bar(name='Coût (km)', x=names, y=costs, marker_color=COLORS["success"], yaxis='y2')
    ])
    fig.update_layout(
        title="Efficacité : Nœuds explorés vs Distance",
        yaxis=dict(title='Nœuds explorés'),
        yaxis2=dict(title='Coût (km)', overlaying='y', side='right'),
        barmode='group', height=400,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def plot_member2_heuristic_comparison(results):
    categories = ['Temps', 'Nœuds explorés', 'Qualité du chemin']
    fig = go.Figure()
    for r in results:
        fig.add_trace(go.Scatterpolar(
            r=[100/max(r['Temps (ms)'], 1), 100/max(r['Nœuds explorés'], 1), 100/max(r['Coût'], 1)],
            theta=categories, fill='toself', name=r['Algorithme'],
            line=dict(color=MEMBER_COLORS.get(r['Algorithme'], COLORS["secondary"]))
        ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True, title="Radar : Performance des heuristiques", height=400,
        paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig

def plot_member3_convergence(history_dict):
    fig = go.Figure()
    for name, history in history_dict.items():
        if history:
            fig.add_trace(go.Scatter(
                x=list(range(len(history))), y=history, mode='lines+markers', name=name,
                line=dict(width=3, color=MEMBER_COLORS.get(name, COLORS["secondary"]))
            ))
    fig.update_layout(title="Convergence des algorithmes locaux",
                      xaxis_title="Itérations", yaxis_title="Coût", height=400,
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig

def plot_member4_optimization_box(results):
    df = pd.DataFrame(results)
    fig = px.box(df, x="Algorithme", y="Coût", color="Algorithme",
                 color_discrete_map=MEMBER_COLORS,
                 title="Stabilité des métaheuristiques")
    fig.update_layout(height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig

def plot_member5_logic_graph():
    fig = go.Figure()
    nodes = ["Faits", "Règle 1", "Règle 2", "Conclusion"]
    fig.add_trace(go.Scatter(x=[0, 1, 1, 2], y=[0, 1, -1, 0], mode='markers+text',
                             text=nodes, textposition="bottom center",
                             marker=dict(size=40, color=[COLORS["primary"], COLORS["secondary"], COLORS["warning"], COLORS["success"]])))
    fig.add_trace(go.Scatter(x=[0, 1, None, 0, 1, None, 1, 2, None, 1, 2],
                             y=[0, 1, None, 0, -1, None, 1, 0, None, -1, 0],
                             mode='lines', line=dict(color=COLORS["dark"], width=2)))
    fig.update_layout(title="Graphe de déduction logique", showlegend=False, height=400,
                      xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                      yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                      paper_bgcolor="rgba(0,0,0,0)")
    return fig

# --- CARTE ---
def _node_coordinate(graph, node):
    attrs = graph.nodes[node]
    lat = attrs.get("lat")
    lon = attrs.get("lon")
    if lat is None: lat = attrs.get("latitude")
    if lon is None: lon = attrs.get("longitude")
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError):
        return None
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    return lat, lon


@lru_cache(maxsize=2048)
def _osrm_edge_geometry(start, end):
    """Return an OSRM road geometry in Folium's (lat, lon) order, if available."""
    lat1, lon1 = start
    lat2, lon2 = end
    url = (f"https://router.project-osrm.org/route/v1/driving/"
           f"{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson")
    try:
        response = requests.get(url, timeout=2.5)
        response.raise_for_status()
        coordinates = response.json()["routes"][0]["geometry"]["coordinates"]
        geometry = [(float(lat), float(lon)) for lon, lat in coordinates]
        if len(geometry) >= 2 and all(math.isfinite(a) and math.isfinite(b) for a, b in geometry):
            return tuple(geometry)
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        pass
    return None


def show_path_comparison_map(graph, paths_dict, visited_dict=None):
    all_coords = []
    for path in paths_dict.values():
        if path:
            for n in path:
                coordinate = _node_coordinate(graph, n) if n in graph else None
                if coordinate:
                    all_coords.append(list(coordinate))
    if not all_coords:
        st.warning("Coordonnées GPS introuvables.")
        return
    center_lat = sum(c[0] for c in all_coords) / len(all_coords)
    center_lon = sum(c[1] for c in all_coords) / len(all_coords)
    m = folium.Map(location=[center_lat, center_lon], zoom_start=6, tiles="OpenStreetMap")
    m.fit_bounds(
        [[min(c[0] for c in all_coords), min(c[1] for c in all_coords)],
         [max(c[0] for c in all_coords), max(c[1] for c in all_coords)]],
        padding=(24, 24),
    )
    route_items = [(name, path) for name, path in paths_dict.items() if path and len(path) >= 2]
    if visited_dict:
        for name, visited_nodes in visited_dict.items():
            for n in visited_nodes:
                coordinate = _node_coordinate(graph, n) if n in graph else None
                if coordinate:
                    folium.CircleMarker(coordinate, radius=2, color="gray",
                                        weight=1, fill=True, fill_opacity=0.15,
                                        tooltip=f"Exploré par {name}").add_to(m)
    for name, path in route_items:
        coords = []
        for a, b in zip(path, path[1:]):
            if a not in graph or b not in graph:
                continue
            start, end = _node_coordinate(graph, a), _node_coordinate(graph, b)
            if not start or not end:
                continue
            geometry = _osrm_edge_geometry(start, end) or (start, end)
            if coords and coords[-1] == geometry[0]:
                coords.extend(geometry[1:])
            else:
                coords.extend(geometry)
        if len(coords) >= 2:
            layer = folium.FeatureGroup(name=name, show=True).add_to(m)
            folium.PolyLine(coords, color=MEMBER_COLORS.get(name, "gray"),
                            weight=4, opacity=0.9, tooltip=name).add_to(layer)
            for n in (path[0], path[-1]):
                coordinate = _node_coordinate(graph, n) if n in graph else None
                if coordinate:
                    folium.CircleMarker(
                        coordinate, radius=4, color=MEMBER_COLORS.get(name, "gray"),
                        weight=2, fill=True, fill_color="white", fill_opacity=1,
                        tooltip=f"{name}: {graph.nodes[n].get('name', n)}",
                    ).add_to(layer)
    if route_items:
        folium.LayerControl(collapsed=False).add_to(m)
    st_folium(m, width=None, height=500, returned_objects=[])
