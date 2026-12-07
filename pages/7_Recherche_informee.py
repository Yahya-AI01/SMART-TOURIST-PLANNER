import time
import streamlit as st

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.ui import setup, header, section
from algorithms.member2.astar import astar
from algorithms.member2.greedy import greedy
from algorithms.member2.ida_star import ida_star
from visualization.charts import show_path_comparison_map, plot_3d_benchmark, plot_member2_heuristic_comparison

setup("Informed Search")
header(
    "Informed Search : recherche informée",
    "A*, Greedy et IDA* utilisent une heuristique, ici la distance à vol d'oiseau, pour avancer vers l'arrivée.",
    kicker="Informed Search",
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
    t0 = time.perf_counter(); res_astar = astar(graph, start, goal); t_astar = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_greedy = greedy(graph, start, goal); t_greedy = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_ida = ida_star(graph, start, goal); t_ida = (time.perf_counter() - t0) * 1000

results = [
    {"Algorithme": "A*", "Temps (ms)": t_astar, "Nœuds explorés": res_astar["explored"], "Coût": res_astar["cost"]},
    {"Algorithme": "Greedy", "Temps (ms)": t_greedy, "Nœuds explorés": res_greedy["explored"], "Coût": res_greedy["cost"]},
    {"Algorithme": "IDA*", "Temps (ms)": t_ida, "Nœuds explorés": res_ida["explored"], "Coût": res_ida["cost"]},
]

st.divider()
section(f"Carte : {city_names[start]} → {city_names[goal]}")
show_path_comparison_map(graph, {"A*": res_astar["path"], "Greedy": res_greedy["path"], "IDA*": res_ida["path"]})

st.divider()
section("Profil de chaque algorithme", "Graphique en radar : temps, villes explorées et coût.")
st.plotly_chart(plot_member2_heuristic_comparison(results), use_container_width=True)

st.divider()
section("Vue en trois dimensions")
fig3d = plot_3d_benchmark(results)
if fig3d:
    st.plotly_chart(fig3d, use_container_width=True)
