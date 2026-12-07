# core/itinerary.py
"""
Utilitaires communs pour manipuler les circuits (routes).
"""


def route_length(graph, route, weight="distance_km"):
    """
    Calcule la longueur totale d'un parcours en additionnant les poids
    des arêtes qui le composent.

    Paramètres
    ----------
    graph : networkx.Graph
        Graphe pondéré des villes.
    route : list[str]
        Liste ordonnée de villes, ex. ['CASA', 'RABAT', 'FES'].
    weight : str
        Nom de l'attribut de poids à utiliser ('distance_km' ou 'duration_min').

    Retour
    ------
    float
        Somme des poids. Retourne inf si une arête est absente.
    """
    total = 0.0
    for a, b in zip(route, route[1:]):
        # Si l'arête n'existe pas, le circuit est invalide
        if not graph.has_edge(a, b):
            return float("inf")
        # Récupère le poids (ou 1 par défaut)
        total += float(graph[a][b].get(weight, 1))
    return total