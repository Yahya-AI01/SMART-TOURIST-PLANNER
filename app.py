# app.py
import streamlit as st

from core.data_loader import safe_read_csv
from core.ui import setup, header, section, note, footer

setup("Accueil")
header(
    "Planifier des circuits touristiques au Maroc",
    "Un projet du module IA et éthique. Nous comparons 15 algorithmes d'intelligence artificielle "
    "sur un problème concret : trouver les meilleurs trajets entre les villes du Maroc, "
    "de façon claire et responsable.",
    kicker="Smart Tourist Planner",
)

# --- 1. Problématique ---
section("1. Problématique et objectifs")
col1, col2 = st.columns(2)

with col1:
    st.markdown("**Problématique**")
    note(
        "Comment proposer et optimiser des circuits touristiques au Maroc en tenant compte "
        "de la distance, du temps, du budget et des préférences, tout en gardant des "
        "recommandations transparentes et responsables ?"
    )

with col2:
    st.markdown("**Objectifs**")
    st.markdown("""
- Représenter le Maroc sous forme de graphe : les villes sont les nœuds, les routes sont les arêtes.
- Programmer 15 algorithmes pour la recherche de chemin, l'optimisation de circuit et le raisonnement logique.
- Comparer leurs résultats : temps, villes explorées, qualité du chemin.
- Intégrer une réflexion éthique : transparence, fiabilité, équité.
""")

st.divider()

# --- 2. Les algorithmes ---
section("2. Algorithmes par famille")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Recherche non informée", "Recherche informée", "Optimisation locale", "Métaheuristiques", "Raisonnement logique"]
)

with tab1:
    st.markdown("#### Recherche non informée")
    st.markdown("""
Ces algorithmes ne savent pas où se trouve l'arrivée : ils explorent le graphe méthodiquement.

- **BFS** (parcours en largeur) : explore niveau par niveau. Il trouve le chemin avec le moins d'étapes.
- **DFS** (parcours en profondeur) : va le plus loin possible avant de revenir en arrière. Rapide, mais le chemin n'est pas forcément le meilleur.
- **UCS** (coût uniforme, proche de Dijkstra) : trouve le chemin le plus court en kilomètres.
""")

with tab2:
    st.markdown("#### Recherche informée")
    st.markdown("""
Ces algorithmes utilisent une estimation de la distance restante, ici la distance à vol d'oiseau.

- **A\\*** : combine la distance déjà parcourue et l'estimation restante. Il trouve le chemin optimal, souvent en explorant moins de villes.
- **Greedy** : choisit toujours la ville qui semble la plus proche de l'arrivée. Rapide, mais sans garantie d'optimum.
- **IDA\\*** : une version d'A\\* qui utilise moins de mémoire.
""")

with tab3:
    st.markdown("#### Recherche locale")
    st.markdown("""
Ces algorithmes partent d'une solution et l'améliorent petit à petit.

- **Hill Climbing** : améliore un circuit par échanges successifs. Il peut rester bloqué sur une solution moyenne.
- **Stochastic Hill Climbing** : ajoute du hasard pour éviter ces blocages.
- **Beam Search** : garde seulement les k meilleurs chemins à chaque étape.
""")

with tab4:
    st.markdown("#### Métaheuristiques")
    st.markdown("""
Ces méthodes cherchent le meilleur ordre de visite d'un circuit, en s'aidant du hasard.

- **Algorithme génétique (GA)** : une population de circuits qui se croisent et mutent, génération après génération.
- **Recuit simulé (SA)** : accepte parfois une solution moins bonne pour ne pas rester bloqué.
- **PSO** (essaim de particules) : plusieurs solutions se déplacent en s'inspirant de la meilleure trouvée.
""")

with tab5:
    st.markdown("#### Logique et système expert")
    st.markdown("""
Ici, le programme raisonne à partir de faits et de règles.

- **Chaînage avant** : part des faits du voyageur et en déduit de nouvelles recommandations.
- **Chaînage arrière** : vérifie si un objectif, comme « voyage_parfait », peut être prouvé.
- **Résolution** : vérifie par la logique qu'une conclusion découle bien des clauses de départ.
""")

st.divider()

# --- 3. Données ---
section("3. État des données", "Les données viennent d'OpenStreetMap et d'OSRM.")

col1, col2, col3 = st.columns(3)
datasets = [
    ("Villes", "data/processed/cities_enriched.csv"),
    ("Routes", "data/processed/routes_enriched.csv"),
    ("Attractions", "data/processed/attractions_enriched.csv"),
]
cities_ok = False
for col, (label, path) in zip([col1, col2, col3], datasets):
    df = safe_read_csv(path)
    if df is None:
        col.metric(label, "Non disponible")
    else:
        col.metric(label, len(df))
        if label == "Villes":
            cities_ok = True

st.write("")
if cities_ok:
    st.caption("Les données sont chargées et prêtes à être utilisées.")
else:
    st.warning("Données non disponibles. Vérifiez le dossier `data/processed/`.")

st.divider()

# --- 4. Éthique ---
section("4. Une démarche responsable", "La réflexion éthique fait partie du projet depuis le début.")
st.markdown("""
- **Transparence** : les critères du coût sont affichés (distance 30 %, durée 25 %, budget 35 %, préférences 10 %).
- **Confidentialité** : aucune donnée personnelle n'est stockée.
- **Fiabilité** : les prix et les distances sont présentés comme des estimations.
- **Équité** : le système ne favorise pas une ville parce qu'elle est populaire.
- **Responsabilité** : l'utilisateur garde le dernier mot.
""")
st.caption("Le détail se trouve dans la page « Ethical AI ».")

st.divider()

# --- 5. Navigation ---
section("5. Où aller ensuite", "Utilisez le menu de gauche pour changer de page.")

col_a, col_b = st.columns(2)
with col_a:
    st.markdown("**Pages du projet**")
    st.markdown("""
- **Explore Morocco** : la carte et la liste des villes.
- **Create Itinerary** : créer et optimiser un circuit.
- **Algorithm Benchmark** : comparer les algorithmes de recherche et d'optimisation.
- **Algorithm Visualization** : voir BFS, UCS et A\\* sur la carte.
- **Ethical AI** : la dimension éthique du projet.
""")
with col_b:
    st.markdown("**Pages par membre**")
    st.markdown("""
- **Uninformed Search** : BFS, DFS, UCS.
- **Informed Search** : A\\*, Greedy, IDA\\*.
- **Local Search** : Hill Climbing, Stochastic HC, Beam Search.
- **Metaheuristics** : GA, SA, PSO.
- **Logical Reasoning** : système expert.
""")

footer(
    "Projet réalisé pour le module IA et éthique, décembre 2026. "
    "Sources : OpenStreetMap, OSRM, Data.gov.ma."
)