# pages/4_Algorithm_Visualization.py
import streamlit as st

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.ui import setup, header, section, result, note, footer
from algorithms.member1.bfs import bfs
from algorithms.member1.ucs import ucs
from algorithms.member2.astar import astar
from visualization.charts import show_path_comparison_map

setup("Voir les algorithmes")
header(
    "Voir les algorithmes à l'œuvre",
    "BFS, UCS et A* sur un trajet réel : la carte montre le chemin retenu par chacun "
    "et les villes qu'ils ont explorées en route.",
    kicker="Visualisation",
)

with st.expander("Rappel : comment fonctionnent les trois algorithmes"):
    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown("""
**BFS (parcours en largeur)**

Il explore les villes niveau par niveau. Il trouve le chemin qui passe par le moins d'étapes,
mais il ne regarde pas les distances en kilomètres.
""")
    with t2:
        st.markdown("""
**UCS (coût uniforme)**

Il développe toujours le chemin le moins long jusqu'ici. Il trouve le chemin le plus court en
kilomètres, au prix de beaucoup de villes explorées.
""")
    with t3:
        st.markdown("""
**A\\***

Comme UCS, mais il ajoute une estimation : la distance à vol d'oiseau jusqu'à l'arrivée.
Il garde un résultat optimal et explore en général moins de villes.
""")

st.divider()

# --- Données ---
cities = safe_read_csv("data/processed/cities_enriched.csv")
graph = load_graph()
if cities is None or graph.number_of_nodes() == 0:
    st.warning("Données indisponibles. Vérifiez `cities_enriched.csv` et `routes_enriched.csv`.")
    st.stop()

city_ids = list(graph.nodes)
city_names = {c: graph.nodes[c].get("name", c) for c in city_ids}

section("Le trajet")
col1, col2 = st.columns(2)
with col1:
    start = st.selectbox("Ville de départ", city_ids, format_func=lambda x: city_names[x])
with col2:
    default_dest = 1 if len(city_ids) > 1 and city_ids[0] == start else 0
    destination = st.selectbox("Ville d'arrivée", city_ids, index=default_dest,
                               format_func=lambda x: city_names[x])

if start == destination:
    st.warning("Choisissez deux villes différentes.")
    st.stop()

st.write("")
if st.button("Afficher les chemins", type="primary", use_container_width=True):

    with st.spinner("Calcul en cours..."):
        res_bfs = bfs(graph, start, destination)
        res_ucs = ucs(graph, start, destination)
        res_astar = astar(graph, start, destination)

    st.divider()
    section("Chemins trouvés")
    c1, c2, c3 = st.columns(3)
    for col, label, res, steps in [(c1, "BFS", res_bfs, True), (c2, "UCS", res_ucs, False),
                                   (c3, "A*", res_astar, False)]:
        with col:
            if res["path"]:
                cost = f"{res['cost']} étapes" if steps else f"{res['cost']:.0f} km"
                result(label, " → ".join(city_names[c] for c in res["path"]),
                       f"{cost} · {res['explored']} villes explorées")
            else:
                result(label, found=False)

    st.divider()
    section("Comparaison sur la carte")
    note(
        "<b>Lecture de la carte.</b> Chaque algorithme a sa couleur de ligne : "
        "bleu pour BFS, vert pour UCS, rouge pour A*. "
        "Les points gris sont des villes explorées mais non retenues dans le chemin final.",
        plain=True,
    )
    try:
        show_path_comparison_map(
            graph,
            {"BFS": res_bfs["path"], "UCS": res_ucs["path"], "A*": res_astar["path"]},
            {"BFS": res_bfs["visited_nodes"], "UCS": res_ucs["visited_nodes"],
             "A*": res_astar["visited_nodes"]},
        )
    except Exception as e:
        st.error(f"La carte n'a pas pu s'afficher : {e}")

    if res_bfs["path"] and res_ucs["path"] and res_astar["path"]:
        st.divider()
        section("Analyse")

        if res_bfs["path"] == res_ucs["path"] == res_astar["path"]:
            st.write("Les trois algorithmes ont trouvé exactement le même chemin pour ce trajet.")
        else:
            lines = ["Les trois chemins ne sont pas tous identiques."]
            lines.append("BFS a cherché le moins d'étapes, UCS le moins de kilomètres.")
            if res_astar["path"] == res_ucs["path"]:
                lines.append("A* a trouvé le même chemin qu'UCS.")
            else:
                lines.append("A* a trouvé un chemin différent de celui d'UCS.")
            st.write(" ".join(lines))

        m1, m2, m3 = st.columns(3)
        m1.metric("BFS, villes explorées", res_bfs["explored"])
        m2.metric("UCS, villes explorées", res_ucs["explored"])
        m3.metric("A*, villes explorées", res_astar["explored"])

        counts = {"BFS": res_bfs["explored"], "UCS": res_ucs["explored"], "A*": res_astar["explored"]}
        best = min(counts, key=counts.get)
        st.write("")
        if best == "A*":
            note(
                f"Sur ce trajet, A* explore le moins de villes : {counts['A*']}, contre "
                f"{counts['UCS']} pour UCS et {counts['BFS']} pour BFS. "
                "Son estimation de la distance restante l'aide à aller droit vers l'arrivée."
            )
        else:
            note(f"Sur ce trajet, {best} explore le moins de villes ({counts[best]}).")

    footer(
        "Les différences entre algorithmes se voient surtout sur les longs trajets. "
        "Sur deux villes voisines, les résultats sont souvent identiques."
    )
