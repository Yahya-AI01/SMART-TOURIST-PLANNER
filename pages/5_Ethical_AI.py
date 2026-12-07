# pages/5_Ethical_AI.py
"""Page 5 : la dimension éthique du projet."""
import streamlit as st
import plotly.express as px

from core.data_loader import safe_read_csv
from core.ui import setup, header, section, note, footer

setup("IA responsable")
header(
    "IA responsable et tourisme",
    "Ce projet ne se limite pas à résoudre un problème technique. Cette page explique "
    "les choix que nous avons faits sur la transparence, les données personnelles, "
    "l'équité, la fiabilité et l'impact écologique.",
    kicker="Éthique",
)

# --- 1. Transparence ---
section("1. Transparence", "L'utilisateur peut comprendre pourquoi le programme propose un itinéraire.")

c1, c2 = st.columns(2)
with c1:
    st.markdown("**Ce que l'on peut vérifier**")
    st.markdown("""
- le chemin exact qui est proposé
- le coût détaillé : distance, durée, budget
- le nombre de villes explorées par chaque algorithme
- la courbe de progression des méthodes d'optimisation
- les limites de chaque méthode
""")
with c2:
    st.markdown("**Poids utilisés dans le coût pondéré**")
    st.dataframe(
        {"Critère": ["Distance", "Durée", "Budget", "Préférences"], "Poids (%)": [30, 25, 35, 10]},
        use_container_width=True, hide_index=True,
    )
    st.caption("Ces poids sont écrits dans le code et peuvent être modifiés.")

st.divider()

# --- 2. Confidentialité ---
section("2. Données personnelles")
c1, c2 = st.columns(2)
with c1:
    st.markdown("**Ce que l'application ne fait pas**")
    st.markdown("""
- elle ne stocke aucune donnée personnelle
- elle n'utilise aucune base de données
- elle ne suit pas les visiteurs
- les choix sont perdus quand la session se ferme
""")
with c2:
    st.markdown("**Ce qu'elle demande**")
    st.markdown("""
- la ville de départ et la ville d'arrivée
- les étapes souhaitées
- aucun nom, aucune adresse e-mail, aucun numéro de téléphone
""")
note(
    "L'application ne collecte que le strict nécessaire, ce qui va dans le sens du principe "
    "de minimisation des données du RGPD.",
    plain=True,
)

st.divider()

# --- 3. Équité ---
section("3. Équité", "Les petites villes ne doivent pas disparaître derrière les grandes.")
c1, c2 = st.columns(2)
with c1:
    st.markdown("""
Les algorithmes ne reçoivent aucune information sur l'âge, le genre ou la nationalité
de l'utilisateur. Ils ne favorisent pas non plus une ville parce qu'elle est connue :
ils comparent seulement des distances, des durées et des coûts.
""")
    st.markdown("""
Par contre, le **nombre d'attractions** dépend des données OpenStreetMap, qui décrivent
mieux les zones urbaines que les zones rurales. Les graphiques ci-contre en sont le reflet.
""")
with c2:
    attractions = safe_read_csv("data/processed/attractions_enriched.csv")
    cities = safe_read_csv("data/processed/cities_enriched.csv")
    if attractions is not None and cities is not None and "city_id" in attractions.columns:
        counts = (
            attractions.groupby("city_id").size().reset_index(name="Attractions")
            .merge(cities[["city_id", "name"]], on="city_id", how="left")
            .rename(columns={"name": "Ville"})
            .sort_values("Attractions", ascending=False)
        )
        top = counts.head(8)
        fig = px.bar(top, x="Attractions", y="Ville", orientation="h",
                     title="Attractions enregistrées par ville (8 premières)",
                     color_discrete_sequence=["#9c4a2f"])
        fig.update_layout(height=320, yaxis={"categoryorder": "total ascending"},
                          margin=dict(l=10, r=10, t=50, b=10),
                          plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Les données d'attractions ne sont pas disponibles pour afficher ce graphique.")

st.divider()

# --- 4. Fiabilité ---
section("4. Fiabilité des données", "Les résultats valent ce que valent les données de départ.")
note(
    "Les distances et durées viennent d'OpenStreetMap et d'OSRM, avec une marge d'erreur "
    "d'environ 5 %. Les prix sont une simple estimation à 0,8 MAD par km. Certaines "
    "attractions sont des hôtels ou des lieux sans intérêt touristique. "
    "Vérifiez toujours les prix et les disponibilités avant de réserver."
)
st.dataframe(
    {
        "Donnée": ["Distance", "Durée", "Prix", "Attractions"],
        "Source": ["OpenStreetMap", "OSRM", "Estimation", "OpenStreetMap"],
        "Fiabilité estimée": ["Haute", "Haute", "Basse", "Moyenne"],
    },
    use_container_width=True, hide_index=True,
)
st.caption("Le niveau de fiabilité est un jugement de l'équipe, pas une mesure.")

st.divider()

# --- 5. Responsabilité ---
section("5. Responsabilité")
st.markdown("""
- Le programme **propose** des itinéraires, il ne **décide** pas à la place de l'utilisateur.
- Il ne remplace pas un agent de voyage.
- Les algorithmes ont des limites connues : risque de bloquer sur une solution moyenne (optimum local) et résultats qui changent un peu d'un lancement à l'autre (méthodes aléatoires).
""")

st.divider()

# --- 6. Environnement ---
section("6. Impact écologique", "Estimez les émissions de CO₂ de votre circuit.")
c1, c2 = st.columns(2)
with c1:
    distance = st.slider("Distance totale du circuit (km)", 100, 5000, 1000, 100)
    mode = st.selectbox("Mode de transport", ["Voiture thermique", "Train", "Bus", "Voiture électrique"])
co2_factors = {"Voiture thermique": 0.12, "Train": 0.03, "Bus": 0.05, "Voiture électrique": 0.02}
co2 = distance * co2_factors[mode]
with c2:
    m1, m2 = st.columns(2)
    m1.metric("CO₂ estimé", f"{co2:.0f} kg")
    m2.metric("Arbres pour compenser", f"{co2 / 25:.1f}")
    st.caption("Ordre de grandeur : un arbre absorbe environ 25 kg de CO₂ par an. "
               "Les facteurs d'émission sont des moyennes en kg par km.")
st.caption("Piste d'amélioration : ajouter le CO₂ dans le coût pondéré pour favoriser les transports moins polluants.")

footer("Projet réalisé dans le cadre du module IA et éthique, décembre 2026.")
