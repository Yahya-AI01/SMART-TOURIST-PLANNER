# core/itinerary.py
"""Common utilities for manipulating routes."""

import math


def build_itinerary_route(start, destination, stops=()):
    """Keep the selected visit order between the requested endpoints."""
    endpoints = {start, destination}
    return [start] + [city for city in stops if city not in endpoints] + [destination]


def search_via_waypoints(search_function, graph, start, destination, stops=()):
    """Run a path search for each leg and join the results through all stops."""
    checkpoints = build_itinerary_route(start, destination, stops)
    full_path = []
    visited_nodes = []
    cost = 0.0
    explored = 0

    for origin, target in zip(checkpoints, checkpoints[1:]):
        result = search_function(graph, origin, target)
        explored += result.get("explored", 0)
        visited_nodes.extend(result.get("visited_nodes", []))
        if not result.get("path"):
            return {
                "path": None,
                "cost": float("inf"),
                "explored": explored,
                "visited_nodes": visited_nodes,
            }
        cost += result["cost"]
        full_path.extend(result["path"] if not full_path else result["path"][1:])

    return {"path": full_path, "cost": cost, "explored": explored,
            "visited_nodes": visited_nodes}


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
        try:
            edge_weight = float(graph[a][b].get(weight, 1))
        except (TypeError, ValueError):
            return float("inf")
        if not math.isfinite(edge_weight) or edge_weight < 0:
            return float("inf")
        total += edge_weight
    return total
