import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

from core.data_loader import safe_read_csv
from core.graph_builder import load_graph
from core.ui import setup, header, section, note
from algorithms.member5.forward_chaining import forward_chaining
from algorithms.member5.backward_chaining import backward_chaining
from algorithms.member5.resolution import resolution_entails
from visualization.charts import plot_member5_logic_graph

setup("Logical Reasoning")
header(
    "Logical Reasoning : logique et système expert",
    "Chaînage avant, chaînage arrière et résolution : le programme raisonne à partir de faits et de règles.",
    kicker="Logical Reasoning",
)

# --- Données ---
cities = safe_read_csv("data/processed/cities_enriched.csv")
graph = load_graph()
if cities is None:
    st.stop()

city_ids = list(graph.nodes)
city_names = {c: graph.nodes[c].get("name", c) for c in city_ids}

section("1. Le voyage")
col1, col2 = st.columns(2)
with col1:
    start = st.selectbox("Ville de départ", city_ids, format_func=lambda x: city_names[x])
with col2:
    default_idx = 1 if len(city_ids) > 1 and city_ids[0] == start else 0
    goal = st.selectbox("Ville d'arrivée", city_ids, index=default_idx, format_func=lambda x: city_names[x])

if start == goal:
    st.warning("Choisissez deux villes différentes.")
    st.stop()

# --- Faits et règles ---
route_exists = graph.has_edge(start, goal)

facts = {
    f"depart_{start.lower()}",
    f"arrivee_{goal.lower()}",
    "budget_limite",
    "aime_la_culture",
}
if route_exists:
    facts.add("trajet_direct")

rules = [
    ({"aime_la_culture"}, "recommander_visite_musee"),
    ({"budget_limite", "aime_la_culture"}, "recommander_marrakech"),
    ({"trajet_direct"}, "proposer_itineraire_rapide"),
    ({"budget_limite"}, "eviter_hotels_chers"),
    ({"recommander_visite_musee", "proposer_itineraire_rapide"}, "voyage_parfait"),
]

with st.expander("Voir les faits de départ et les règles"):
    st.markdown("**Faits**")
    st.write(", ".join(sorted(facts)))
    st.markdown("**Règles** (si les conditions sont vraies, alors la conclusion l'est aussi)")
    for conds, concl in rules:
        st.write(f"- {' et '.join(sorted(conds))}  →  {concl}")
if not route_exists:
    st.caption("Il n'y a pas de route directe entre ces deux villes, donc le fait « trajet_direct » n'est pas posé.")

st.divider()
section("2. Résultats du raisonnement")

col_a, col_b = st.columns(2)

with col_a:
    st.markdown("#### Chaînage avant")
    st.caption("On part des faits et on applique les règles pour en tirer de nouveaux faits.")
    res_forward = forward_chaining(facts, rules)
    note("<b>Faits déduits :</b> " + ", ".join(sorted(res_forward["facts"])))
    with st.expander("Règles appliquées"):
        for exp in res_forward["explanations"]:
            st.write(f"- {exp}")

with col_b:
    st.markdown("#### Chaînage arrière")
    st.caption("On part d'un objectif et on vérifie s'il peut être prouvé.")
    goal_query = st.text_input("Objectif à prouver", "voyage_parfait")
    res_backward = backward_chaining(goal_query, facts, rules)
    if res_backward["success"]:
        note(f"L'objectif <b>{goal_query}</b> est prouvé.")
    else:
        note(f"L'objectif <b>{goal_query}</b> ne peut pas être prouvé avec ces faits.", plain=True)
    with st.expander("Arbre de preuve"):
        for exp in res_backward["explanations"]:
            st.write(f"- {exp}")

st.write("")
st.markdown("#### Résolution logique")
st.caption("On cherche une contradiction (la clause vide) pour montrer qu'une conclusion découle des clauses.")
clauses = [{"trajet_possible"}, {"~trajet_possible", "reservation_ok"}]
query_res = "reservation_ok"
if resolution_entails(clauses, query_res):
    note(f"Preuve par résolution : « {query_res} » découle des clauses. "
         f"On suppose ici que le trajet {city_names[start]} → {city_names[goal]} est possible.")
else:
    st.error("La preuve par résolution a échoué.")

st.divider()
section("3. Visualisation")

st.markdown("**Graphe de déduction**")
st.plotly_chart(plot_member5_logic_graph(), use_container_width=True)

st.markdown("**Flux de l'inférence : faits, règles, conclusions**")
fig_flow = go.Figure(data=[go.Sankey(
    node=dict(
        pad=15, thickness=20,
        line=dict(color="#1f2421", width=0.5),
        label=["Faits initiaux", "Règles", "Conclusions", "Objectifs"],
        color=["#9c4a2f", "#3b6ea5", "#4f7a4a", "#c08a2b"],
    ),
    link=dict(
        source=[0, 1, 1, 2],
        target=[1, 2, 3, 3],
        value=[len(facts), len(rules), len(res_forward["facts"]), 1],
    ),
)])
fig_flow.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10),
                       paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig_flow, use_container_width=True)

st.markdown("**Faits activés après le chaînage avant**")
all_facts = list(set(list(facts) + list(res_forward["facts"])))[:10]
data_matrix = [[1 if f in res_forward["facts"] else 0 for f in all_facts]]
fig_heat = px.imshow(
    data_matrix,
    labels=dict(x="Faits", y="", color="Activé"),
    x=all_facts,
    y=["Après chaînage"],
    color_continuous_scale=["#f1ede4", "#9c4a2f"],
)
fig_heat.update_layout(height=260, margin=dict(l=10, r=10, t=10, b=10),
                       paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig_heat, use_container_width=True)
