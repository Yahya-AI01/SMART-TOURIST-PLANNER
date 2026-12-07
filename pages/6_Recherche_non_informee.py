import time
import streamlit as st

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.ui import setup, header, section
from algorithms.member1.bfs import bfs
from algorithms.member1.dfs import dfs
from algorithms.member1.ucs import ucs
from visualization.charts import show_path_comparison_map, plot_3d_benchmark, plot_member1_search_space

setup("Uninformed Search")
header(
    "Uninformed Search : recherche non informée",
    "BFS, DFS et UCS cherchent un chemin sans connaître la position de l'arrivée.",
    kicker="Uninformed Search",
)

cities = safe_read_csv("data/processed/cities_enriched.csv")
graph = load_graph()
if cities is None:
    st.stop()

city_ids = list(graph.nodes)
city_names = {c: graph.nodes[c].get("name", c) for c in city_ids}

col1, col2 = st.columns(2)
with col1:
    start = st.selectbox("Ville de départ", city_ids, format_func=lambda x: city_names[x])
with col2:
    default_idx = 1 if len(city_ids) > 1 and city_ids[0] == start else 0
    goal = st.selectbox("Ville d'arrivée", city_ids, index=default_idx, format_func=lambda x: city_names[x])

if start == goal:
    st.warning("Choisissez deux villes différentes.")
    st.stop()

with st.spinner("Calcul en cours..."):
    t0 = time.perf_counter(); res_bfs = bfs(graph, start, goal); t_bfs = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_dfs = dfs(graph, start, goal); t_dfs = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_ucs = ucs(graph, start, goal); t_ucs = (time.perf_counter() - t0) * 1000

inf = float("inf")
results = [
    {"Algorithme": "BFS", "Temps (ms)": t_bfs, "Nœuds explorés": res_bfs["explored"],
     "Coût": res_bfs["cost"] if res_bfs["cost"] != inf else 9999},
    {"Algorithme": "DFS", "Temps (ms)": t_dfs, "Nœuds explorés": res_dfs["explored"],
     "Coût": res_dfs["cost"] if res_dfs["cost"] != inf else 9999},
    {"Algorithme": "UCS", "Temps (ms)": t_ucs, "Nœuds explorés": res_ucs["explored"],
     "Coût": res_ucs["cost"]},
]

st.divider()
section(f"Carte : {city_names[start]} → {city_names[goal]}")
show_path_comparison_map(graph, {"BFS": res_bfs["path"], "DFS": res_dfs["path"], "UCS": res_ucs["path"]})

st.divider()
section("Villes explorées et coût", "Un point par algorithme.")
st.plotly_chart(plot_member1_search_space(results), use_container_width=True)

st.divider()
section("Vue en trois dimensions", "Temps, villes explorées et coût.")
fig3d = plot_3d_benchmark(results)
if fig3d:
    st.plotly_chart(fig3d, use_container_width=True)
