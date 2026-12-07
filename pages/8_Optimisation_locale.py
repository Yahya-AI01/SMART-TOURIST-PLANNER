import time
import streamlit as st

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.ui import setup, header, section, note
from algorithms.member3.hill_climbing import hill_climbing
from algorithms.member3.stochastic_hill_climbing import stochastic_hill_climbing
from algorithms.member3.beam_search import beam_search
# AJOUT de l'import de la carte
from visualization.charts import plot_3d_benchmark, plot_member3_convergence, plot_benchmark_bars, show_path_comparison_map

setup("Local Search")
header(
    "Local Search : recherche locale",
    "Hill Climbing, Stochastic Hill Climbing et Beam Search améliorent une solution pas à pas, "
    "sans explorer tout le graphe.",
    kicker="Local Search",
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
    end_city = st.selectbox("Ville d'arrivée", city_ids, index=default_idx, format_func=lambda x: city_names[x])

if start == end_city:
    st.warning("Choisissez deux villes différentes.")
    st.stop()

# Circuit de test : deux villes intermédiaires prises dans la liste
intermediate = [c for c in city_ids if c not in [start, end_city]][:2]
route = [start] + intermediate + [end_city, start]
note(
    "Circuit de test : " + " → ".join(city_names[c] for c in route) + ". "
    "Hill Climbing et Stochastic HC travaillent sur ce circuit ; Beam Search cherche un chemin "
    "entre le départ et l'arrivée.",
    plain=True,
)

with st.spinner("Optimisation en cours..."):
    t0 = time.perf_counter(); res_hc = hill_climbing(graph, route); t_hc = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_shc = stochastic_hill_climbing(graph, route); t_shc = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_beam = beam_search(graph, start, end_city); t_beam = (time.perf_counter() - t0) * 1000

results = [
    {"Algorithme": "Hill Climbing", "Temps (ms)": t_hc, "Nœuds explorés": res_hc["explored"], "Coût": res_hc["cost"]},
    {"Algorithme": "Stochastic HC", "Temps (ms)": t_shc, "Nœuds explorés": res_shc["explored"], "Coût": res_shc["cost"]},
    {"Algorithme": "Beam Search", "Temps (ms)": t_beam, "Nœuds explorés": res_beam["explored"], "Coût": res_beam["cost"]},
]

# --- AJOUT DE LA CARTE ICI ---
st.divider()
section("Carte du trajet (Beam Search)", "Affichage du chemin trouvé entre la ville de départ et la ville d'arrivée.")
try:
    # On affiche le chemin trouvé par Beam Search
    show_path_comparison_map(
        graph,
        {"Beam Search": res_beam["path"]},
        {"Beam Search": res_beam["visited_nodes"]} if "visited_nodes" in res_beam else None
    )
except Exception as e:
    st.error(f"Carte indisponible : {e}")

st.divider()
section("Courbe de convergence", "Le coût du circuit au fil des itérations.")
hist = {}
if "history" in res_hc:
    hist["Hill Climbing"] = res_hc["history"]
if "history" in res_shc:
    hist["Stochastic HC"] = res_shc["history"]
st.plotly_chart(plot_member3_convergence(hist), use_container_width=True)

st.divider()
section("Temps d'exécution")
st.plotly_chart(plot_benchmark_bars(results), use_container_width=True)

st.divider()
section("Vue en trois dimensions")
fig3d = plot_3d_benchmark(results)
if fig3d:
    st.plotly_chart(fig3d, use_container_width=True)