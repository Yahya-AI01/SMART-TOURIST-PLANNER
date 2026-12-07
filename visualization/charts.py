# visualization/charts.py
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import folium
import streamlit as st
from streamlit_folium import st_folium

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
def show_path_comparison_map(graph, paths_dict, visited_dict=None):
    all_coords = []
    for path in paths_dict.values():
        if path:
            for n in path:
                lat = graph.nodes[n].get("lat") or graph.nodes[n].get("latitude")
                lon = graph.nodes[n].get("lon") or graph.nodes[n].get("longitude")
                if lat is not None and lon is not None:
                    all_coords.append([float(lat), float(lon)])
    if not all_coords:
        st.warning("Coordonnées GPS introuvables.")
        return
    center_lat = sum(c[0] for c in all_coords) / len(all_coords)
    center_lon = sum(c[1] for c in all_coords) / len(all_coords)
    m = folium.Map(location=[center_lat, center_lon], zoom_start=6, tiles="OpenStreetMap")
    offsets = {name: (i - len(paths_dict)/2) * 0.01 for i, name in enumerate(paths_dict.keys())}
    markers_added = set()
    if visited_dict:
        for name, visited_nodes in visited_dict.items():
            for n in visited_nodes:
                lat = graph.nodes[n].get("lat") or graph.nodes[n].get("latitude")
                lon = graph.nodes[n].get("lon") or graph.nodes[n].get("longitude")
                if lat and lon:
                    folium.CircleMarker([float(lat), float(lon)], radius=3, color="gray",
                                        fill=True, fill_opacity=0.3,
                                        tooltip=f"Exploré par {name}").add_to(m)
    for name, path in paths_dict.items():
        if not path or len(path) < 2: continue
        coords = []
        for n in path:
            lat = graph.nodes[n].get("lat") or graph.nodes[n].get("latitude")
            lon = graph.nodes[n].get("lon") or graph.nodes[n].get("longitude")
            if lat is not None and lon is not None:
                coords.append([float(lat) + offsets.get(name, 0), float(lon) + offsets.get(name, 0)])
        if len(coords) >= 2:
            folium.PolyLine(coords, color=MEMBER_COLORS.get(name, "gray"),
                            weight=6, opacity=0.9, tooltip=f"{name}").add_to(m)
            for i, n in enumerate(path):
                real_lat = graph.nodes[n].get("lat") or graph.nodes[n].get("latitude")
                real_lon = graph.nodes[n].get("lon") or graph.nodes[n].get("longitude")
                if real_lat and real_lon:
                    coord_tuple = (float(real_lat), float(real_lon))
                    if coord_tuple not in markers_added:
                        folium.CircleMarker(coord_tuple, radius=5, color="black",
                                            fill=True, fill_color="white", fill_opacity=1,
                                            popup=f"{graph.nodes[n].get('name', n)}").add_to(m)
                        markers_added.add(coord_tuple)
    st_folium(m, width=None, height=500, returned_objects=[])