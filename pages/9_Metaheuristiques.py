import time
import streamlit as st

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.ui import setup, header, section, footer
from algorithms.member4.genetic_algorithm import genetic_algorithm
from algorithms.member4.simulated_annealing import simulated_annealing
from algorithms.member4.pso import pso
# AJOUT de l'import de la carte
from visualization.charts import plot_3d_benchmark, plot_member4_optimization_box, show_path_comparison_map

setup("Metaheuristics")
header(
    "Metaheuristics : métaheuristiques",
    "Le recuit simulé (SA), l'algorithme génétique (GA) et l'essaim de particules (PSO) "
    "cherchent le meilleur ordre de visite d'un circuit.",
    kicker="Metaheuristics",
)

cities = safe_read_csv("data/processed/cities_enriched.csv")
graph = load_graph()
if cities is None:
    st.stop()

city_ids = list(graph.nodes)
city_names = {c: graph.nodes[c].get("name", c) for c in city_ids}

start = st.selectbox("Ville de départ", city_ids, format_func=lambda x: city_names[x])
others = [c for c in city_ids if c != start]
selected = st.multiselect(
    "Villes à visiter",
    others,
    default=others[:3],
    format_func=lambda x: city_names[x],
)

if len(selected) < 2:
    st.warning("Choisissez au moins deux villes pour former un circuit.")
    st.stop()

route = [start] + selected + [start]

with st.spinner("Calcul en cours..."):
    t0 = time.perf_counter(); res_sa = simulated_annealing(graph, route); t_sa = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_ga = genetic_algorithm(graph, route); t_ga = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); res_pso = pso(graph, route); t_pso = (time.perf_counter() - t0) * 1000

results = [
    {"Algorithme": "SA", "Temps (ms)": t_sa, "Nœuds explorés": res_sa["explored"], "Coût": res_sa["cost"]},
    {"Algorithme": "GA", "Temps (ms)": t_ga, "Nœuds explorés": res_ga["explored"], "Coût": res_ga["cost"]},
    {"Algorithme": "PSO", "Temps (ms)": t_pso, "Nœuds explorés": res_pso["explored"], "Coût": res_pso["cost"]},
]

# --- AJOUT DE LA CARTE AVEC LES 3 ALGORITHMES ---
st.divider()
section("Carte des circuits optimisés", "Affichage des 3 circuits trouvés par les métaheuristiques.")
try:
    # On passe un dictionnaire avec les 3 chemins
    show_path_comparison_map(
        graph,
        {
            "Simulated Annealing": res_sa["path"],
            "Genetic Algorithm": res_ga["path"],
            "PSO": res_pso["path"]
        },
        # On peut aussi passer les nœuds visités si tes algos les retournent
        None 
    )
except Exception as e:
    st.error(f"Carte indisponible : {e}")

st.divider()
section("Courbes de convergence", "Plus la courbe descend, meilleur est le circuit.")
col_a, col_b, col_c = st.columns(3)
for col, title, res in [(col_a, "Simulated Annealing", res_sa),
                        (col_b, "Genetic Algorithm", res_ga),
                        (col_c, "PSO", res_pso)]:
    if "history" in res:
        with col:
            st.markdown(f"**{title}**")
            st.line_chart(res["history"])

st.divider()
section("Stabilité des résultats", "Ces méthodes utilisent le hasard : deux lancements peuvent donner deux résultats.")
st.plotly_chart(plot_member4_optimization_box(results), use_container_width=True)

st.divider()
section("Vue en trois dimensions")
fig3d = plot_3d_benchmark(results)
if fig3d:
    st.plotly_chart(fig3d, use_container_width=True)