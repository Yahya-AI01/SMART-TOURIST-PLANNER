# pages/3_Algorithm_Benchmark.py
import time
import streamlit as st

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.ui import setup, header, section, note, footer

from algorithms.member1.bfs import bfs
from algorithms.member1.dfs import dfs
from algorithms.member1.ucs import ucs
from algorithms.member2.astar import astar
from algorithms.member2.greedy import greedy
from algorithms.member2.ida_star import ida_star
from algorithms.member3.hill_climbing import hill_climbing
from algorithms.member3.stochastic_hill_climbing import stochastic_hill_climbing
from algorithms.member3.beam_search import beam_search
from algorithms.member4.simulated_annealing import simulated_annealing
from algorithms.member4.genetic_algorithm import genetic_algorithm
from algorithms.member4.pso import pso
from algorithms.member5.forward_chaining import forward_chaining
from algorithms.member5.backward_chaining import backward_chaining
from algorithms.member5.resolution import resolution_entails

from visualization.charts import plot_benchmark_bars, plot_3d_benchmark

setup("Comparaison des algorithmes")
header(
    "Comparaison des algorithmes",
    "On compare les 15 algorithmes par famille : recherche de chemin, circuits et raisonnement."
    " The same inputs are used within each family.",
    kicker="Mesures",
)

# --- Données ---
cities = safe_read_csv("data/processed/cities_enriched.csv")
graph = load_graph()
if cities is None or graph.number_of_nodes() == 0:
    st.warning("Données indisponibles. Vérifiez `cities_enriched.csv` et `routes_enriched.csv`.")
    st.stop()

city_ids = list(graph.nodes)
city_names = {c: graph.nodes[c].get("name", c) for c in city_ids}

# --- Paramètres ---
section("Paramètres du test")
col1, col2 = st.columns(2)
with col1:
    start = st.selectbox("Ville de départ", city_ids, format_func=lambda x: city_names[x])
with col2:
    default_dest_index = 1 if len(city_ids) > 1 and city_ids[0] == start else 0
    destination = st.selectbox("Ville d'arrivée", city_ids, index=default_dest_index,
                               format_func=lambda x: city_names[x])

if start == destination:
    st.warning("Choisissez deux villes différentes.")
    st.stop()

selected = st.multiselect(
    "Étapes pour le circuit (facultatif)",
    [c for c in city_ids if c not in [start, destination]],
    format_func=lambda x: city_names[x],
    help="Nécessaire pour tester les algorithmes d'optimisation de circuit.",
)

st.write("")
if st.button("Lancer la comparaison", type="primary", use_container_width=True):

    # ===== 1. Recherche de chemin =====
    st.divider()
    section("1. Recherche de chemin", "Six algorithmes cherchent le chemin entre les deux villes.")

    searchers = [
        ("BFS", lambda: bfs(graph, start, destination), "Non informé"),
        ("DFS", lambda: dfs(graph, start, destination), "Non informé"),
        ("UCS", lambda: ucs(graph, start, destination), "Non informé"),
        ("A*", lambda: astar(graph, start, destination), "Informé"),
        ("Greedy", lambda: greedy(graph, start, destination), "Informé"),
        ("IDA*", lambda: ida_star(graph, start, destination), "Informé"),
    ]

    results = []
    progress = st.progress(0)
    for idx, (name, fn, category) in enumerate(searchers):
        t0 = time.perf_counter()
        try:
            res = fn()
            elapsed = (time.perf_counter() - t0) * 1000
            ok = bool(res["path"])
            results.append({
                "Algorithme": name,
                "Catégorie": category,
                "Trouvé": "Oui" if ok else "Non",
                "Chemin": " → ".join(city_names[c] for c in res["path"]) if ok else "-",
                "Coût (km)": round(res["cost"], 2) if ok and res["cost"] != float("inf") else "-",
                "Temps (ms)": round(elapsed, 2),
                "Nœuds explorés": res["explored"],
            })
        except Exception:
            results.append({"Algorithme": name, "Catégorie": category, "Trouvé": "Non",
                            "Chemin": "-", "Coût (km)": "-", "Temps (ms)": 0, "Nœuds explorés": 0})
        progress.progress((idx + 1) / len(searchers))
    progress.empty()

    st.dataframe(results, use_container_width=True, hide_index=True)

    valid = [r for r in results if r["Temps (ms)"] > 0]
    if valid:
        st.markdown("#### Temps d'exécution")
        st.plotly_chart(plot_benchmark_bars(valid), use_container_width=True)

        st.markdown("#### Vue en trois dimensions")
        st.caption("Temps, villes explorées et coût sur un même graphique.")
        data_3d = []
        for r in valid:
            try:
                cost_val = float(r["Coût (km)"]) if r["Coût (km)"] != "-" else 0
            except (TypeError, ValueError):
                cost_val = 0
            data_3d.append({"Algorithme": r["Algorithme"], "Temps (ms)": r["Temps (ms)"],
                            "Nœuds explorés": r["Nœuds explorés"], "Coût": cost_val})
        fig3d = plot_3d_benchmark(data_3d)
        if fig3d:
            st.plotly_chart(fig3d, use_container_width=True)

        best_time = min(valid, key=lambda x: x["Temps (ms)"])
        best_nodes = min(valid, key=lambda x: x["Nœuds explorés"])
        st.markdown("#### Ce qu'on peut en retenir")
        note(
            f"Le plus rapide est <b>{best_time['Algorithme']}</b> ({best_time['Temps (ms)']} ms). "
            f"Celui qui explore le moins de villes est <b>{best_nodes['Algorithme']}</b> "
            f"({best_nodes['Nœuds explorés']} villes).<br>"
            "En général, A* et Greedy explorent moins de villes que BFS ou DFS, "
            "parce qu'ils s'appuient sur la distance à vol d'oiseau pour avancer vers l'arrivée."
        )

    # ===== 2. Reasoning algorithms =====
    st.divider()
    section("2. Raisonnement logique", "Trois algorithmes évalués sur la même base de règles.")
    logic_facts = {"aime_la_culture", "budget_limite"}
    if graph.has_edge(start, destination):
        logic_facts.add("trajet_direct")
    logic_rules = [
        ({"aime_la_culture"}, "recommander_visite_musee"),
        ({"budget_limite", "aime_la_culture"}, "recommander_marrakech"),
        ({"trajet_direct"}, "proposer_itineraire_rapide"),
        ({"recommander_visite_musee", "proposer_itineraire_rapide"}, "voyage_parfait"),
    ]
    logic_clauses = [{"trajet_possible"} if graph.has_edge(start, destination)
                     else {"~trajet_possible"}, {"~trajet_possible", "reservation_ok"}]
    logic_runs = [
        ("Forward Chaining", lambda: forward_chaining(logic_facts, logic_rules)),
        ("Backward Chaining", lambda: backward_chaining("voyage_parfait", logic_facts, logic_rules)),
        ("Resolution", lambda: resolution_entails(logic_clauses, "reservation_ok")),
    ]
    logic_rows = []
    for name, function in logic_runs:
        started = time.perf_counter()
        try:
            outcome = function()
            status = ("Oui" if outcome.get("success") else "Non") if isinstance(outcome, dict) else (
                "Oui" if outcome else "Non")
            error = ""
        except Exception as exc:
            status, error = "Erreur", str(exc)
        logic_rows.append({"Algorithme": name, "Résultat": status,
                           "Temps (ms)": round((time.perf_counter() - started) * 1000, 3),
                           "Erreur": error})
    st.dataframe(logic_rows, use_container_width=True, hide_index=True)

    # ===== 3. Optimisation de circuit =====
    st.divider()
    if not selected:
        st.info("Ajoutez des étapes plus haut pour comparer aussi les algorithmes d'optimisation de circuit.")
        st.stop()

    section("2. Optimisation de circuit",
            "Six algorithmes cherchent le meilleur ordre de visite pour réduire la distance totale.")

    initial_route = [start] + selected + [start]
    optimizers = [
        ("Hill Climbing", lambda: hill_climbing(graph, initial_route)),
        ("Stochastic HC", lambda: stochastic_hill_climbing(graph, initial_route)),
        ("Beam Search", lambda: beam_search(graph, start, selected[-1] if selected else destination)),
        ("Simulated Annealing", lambda: simulated_annealing(graph, initial_route)),
        ("Genetic Algorithm", lambda: genetic_algorithm(graph, initial_route)),
        ("PSO", lambda: pso(graph, initial_route)),
    ]

    opt_results = []
    progress2 = st.progress(0)
    for idx, (name, fn) in enumerate(optimizers):
        t0 = time.perf_counter()
        try:
            res = fn()
            elapsed = (time.perf_counter() - t0) * 1000
            circuit = res["path"]
            opt_results.append({
                "Algorithme": name,
                "Trouvé": "Oui" if circuit else "Non",
                "Circuit": " → ".join(city_names[c] for c in circuit) if circuit else "-",
                "Coût (km)": round(res["cost"], 2) if circuit else "-",
                "Temps (ms)": round(elapsed, 2),
                "Nœuds explorés": res["explored"],
            })
        except Exception:
            opt_results.append({"Algorithme": name, "Trouvé": "Non", "Circuit": "-",
                                "Coût (km)": "-", "Temps (ms)": 0, "Nœuds explorés": 0})
        progress2.progress((idx + 1) / len(optimizers))
    progress2.empty()

    st.dataframe(opt_results, use_container_width=True, hide_index=True)

    valid_opt = [r for r in opt_results if r["Temps (ms)"] > 0]
    if valid_opt:
        st.markdown("#### Temps d'exécution")
        st.plotly_chart(plot_benchmark_bars(valid_opt), use_container_width=True)

        st.markdown("#### Vue en trois dimensions")
        data_3d_opt = []
        for r in valid_opt:
            try:
                cost_val = float(r["Coût (km)"]) if r["Coût (km)"] != "-" else 0
            except (TypeError, ValueError):
                cost_val = 0
            data_3d_opt.append({"Algorithme": r["Algorithme"], "Temps (ms)": r["Temps (ms)"],
                                "Nœuds explorés": r["Nœuds explorés"], "Coût": cost_val})
        fig3d_opt = plot_3d_benchmark(data_3d_opt)
        if fig3d_opt:
            st.plotly_chart(fig3d_opt, use_container_width=True)

        def cost_of(r):
            return float(r["Coût (km)"]) if r["Coût (km)"] != "-" else float("inf")

        best_cost = min(valid_opt, key=cost_of)
        best_speed = min(valid_opt, key=lambda x: x["Temps (ms)"])
        st.markdown("#### Ce qu'on peut en retenir")
        note(
            f"Le meilleur circuit est celui de <b>{best_cost['Algorithme']}</b> "
            f"({best_cost['Coût (km)']} km). Le plus rapide est <b>{best_speed['Algorithme']}</b> "
            f"({best_speed['Temps (ms)']} ms).<br>"
            "Les métaheuristiques (SA, GA, PSO) sont souvent plus lentes, mais elles évitent "
            "mieux les mauvaises solutions que Hill Climbing. C'est un compromis entre temps et qualité."
        )

    footer("Les résultats peuvent changer d'un lancement à l'autre : SA, GA et PSO utilisent le hasard.")
