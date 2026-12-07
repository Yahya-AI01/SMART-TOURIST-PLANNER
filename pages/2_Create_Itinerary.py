# pages/2_Create_Itinerary.py
import math
import streamlit as st

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.cost_function import itinerary_cost
from core.itinerary import route_length, build_itinerary_route, search_via_waypoints
from core.ui import setup, header, section, result, footer

from algorithms.member1.bfs import bfs
from algorithms.member1.ucs import ucs
from algorithms.member2.astar import astar
from algorithms.member2.greedy import greedy
from algorithms.member4.simulated_annealing import simulated_annealing
from algorithms.member4.genetic_algorithm import genetic_algorithm
from algorithms.member4.pso import pso

from visualization.charts import show_path_comparison_map

setup("Créer un itinéraire")
header(
    "Créer un itinéraire",
    "Choisissez un départ, une arrivée et, si vous le souhaitez, des étapes. "
    "Le programme cherche le meilleur trajet et le meilleur ordre de visite.",
    kicker="Planification",
)

# --- Données ---
cities = safe_read_csv("data/processed/cities_enriched.csv")
if cities is None:
    st.warning("Les données des villes sont manquantes (`cities_enriched.csv`).")
    st.stop()

graph = load_graph()
if graph.number_of_nodes() == 0:
    st.warning("Le graphe est vide. Vérifiez `cities_enriched.csv` et `routes_enriched.csv`.")
    st.stop()

city_ids = list(graph.nodes)
city_names = {c: graph.nodes[c].get("name", c) for c in city_ids}

# --- 1. Trajet ---
section("1. Le trajet")
col1, col2 = st.columns(2)
with col1:
    start = st.selectbox("Ville de départ", city_ids, format_func=lambda x: city_names[x])
with col2:
    default_dest_index = 1 if len(city_ids) > 1 and city_ids[0] == start else 0
    destination = st.selectbox("Ville d'arrivée", city_ids, index=default_dest_index,
                               format_func=lambda x: city_names[x])

if start == destination:
    st.warning("Choisissez deux villes différentes pour le départ et l'arrivée.")
    st.stop()

st.divider()

# --- 2. Étapes ---
section("2. Les étapes (facultatif)", "Ajoutez les villes que vous voulez visiter en chemin.")
selected = st.multiselect(
    "Villes à visiter",
    [c for c in city_ids if c not in [start, destination]],
    format_func=lambda x: city_names[x],
)

st.divider()

# --- 3. Algorithme ---
section(
    "3. La méthode d'optimisation",
    "Elle sert à trouver le meilleur ordre de visite des étapes. "
    "Ces trois méthodes sont utiles dès que le circuit compte plusieurs villes.",
)
algorithm = st.selectbox(
    "Méthode",
    ["Simulated Annealing", "Genetic Algorithm", "PSO"],
    help="Recuit simulé, algorithme génétique ou essaim de particules.",
)

st.write("")
if st.button("Lancer le calcul", type="primary", use_container_width=True):

    # --- Recherche de chemin ---
    with st.spinner("Recherche des chemins..."):
        res_bfs = search_via_waypoints(bfs, graph, start, destination, selected)
        res_ucs = search_via_waypoints(ucs, graph, start, destination, selected)
        res_astar = search_via_waypoints(astar, graph, start, destination, selected)
        res_greedy = search_via_waypoints(greedy, graph, start, destination, selected)

    st.divider()
    section("Chemins entre les deux villes", "Quatre algorithmes de recherche, comparés sur le même trajet.")

    def show(col, label, res, unit):
        with col:
            if res["path"]:
                cost = f"{res['cost']} étapes" if unit == "steps" else f"{res['cost']:.0f} km"
                result(label, " → ".join(city_names[c] for c in res["path"]),
                       f"{cost} · {res['explored']} villes explorées")
            else:
                result(label, found=False)

    c1, c2, c3, c4 = st.columns(4)
    show(c1, "BFS", res_bfs, "steps")
    show(c2, "UCS", res_ucs, "km")
    show(c3, "A*", res_astar, "km")
    show(c4, "Greedy", res_greedy, "km")

    st.write("")
    st.markdown("#### Les chemins sur la carte")
    try:
        show_path_comparison_map(
            graph,
            {"BFS": res_bfs["path"], "UCS": res_ucs["path"],
             "A*": res_astar["path"], "Greedy": res_greedy["path"]},
        )
    except Exception as e:
        st.error(f"La carte n'a pas pu s'afficher : {e}")

    st.divider()

    # --- Circuit ---
    if not selected:
        st.info("Ajoutez des étapes plus haut pour optimiser un circuit complet.")
        st.stop()

    section("Circuit optimisé", f"Méthode utilisée : {algorithm}.")

    initial_route = build_itinerary_route(start, destination, selected)
    with st.spinner(f"Optimisation avec {algorithm}..."):
        if algorithm == "Simulated Annealing":
            res = simulated_annealing(graph, initial_route)
        elif algorithm == "Genetic Algorithm":
            res = genetic_algorithm(graph, initial_route)
        else:
            res = pso(graph, initial_route)

    best = res["path"]
    if not best or not math.isfinite(res["cost"]):
        st.error("Aucun ordre de visite ne relie toutes les étapes au départ et à l’arrivée.")
        st.stop()

    st.markdown("#### Circuit optimisé sur la carte")
    show_path_comparison_map(graph, {f"{algorithm} optimisé": best})

    result("Meilleur ordre trouvé", " → ".join(city_names[c] for c in best), color="#9c4a2f")
    st.write("")

    distance = route_length(graph, best, "distance_km")
    duration = route_length(graph, best, "duration_min")
    budget = distance * 0.8  # estimation : 0,8 MAD par km

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Distance totale", f"{distance:.0f} km")
    m2.metric("Durée estimée", f"{duration / 60:.1f} h")
    m3.metric("Budget estimé", f"{budget:.0f} MAD")
    m4.metric("Coût pondéré", f"{itinerary_cost(distance, duration / 60, budget):.4f}")

    if res.get("history"):
        st.markdown("#### Évolution du coût pendant le calcul")
        st.caption("Plus la courbe descend, meilleur est le circuit trouvé.")
        st.line_chart(res["history"])

    footer(
        f"Villes explorées : {res['explored']}. Le budget est une estimation à 0,8 MAD par km : "
        "vérifiez les vrais tarifs avant de réserver."
    )
