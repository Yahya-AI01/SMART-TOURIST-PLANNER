# algorithms/member3/beam_search.py
"""
Beam Search (recherche heuristique, Chap2).
Conserve uniquement les k meilleurs candidats à chaque niveau.
"""

from core.itinerary import route_length
from algorithms.member2.astar import make_heuristic


def beam_search(graph, start, goal, beam_width=3, max_depth=10, weight="distance_km"):
    """
    Recherche en faisceau.

    Paramètres
    ----------
    beam_width : int
        Nombre de candidats conservés à chaque niveau.
    max_depth : int
        Profondeur maximale d'exploration.

    Retour
    ------
    dict
        {"path": list[str] | None,
         "cost": float,
         "explored": int}
    """
    if start not in graph or goal not in graph:
        return {"path": None, "cost": float("inf"), "explored": 0}

    if start == goal:
        return {"path": [start], "cost": 0.0, "explored": 1}

    if beam_width <= 0 or max_depth <= 0:
        return {"path": None, "cost": float("inf"), "explored": 0}

    beam = [[start]]
    explored = 0
    heuristic = make_heuristic(graph, goal, weight)

    for _ in range(max_depth):
        candidates = []
        for path in beam:
            node = path[-1]

            # But atteint ?
            if node == goal:
                return {
                    "path": path,
                    "cost": route_length(graph, path, weight),
                    "explored": explored,
                }

            # Étendre chaque voisin non visité
            for nb in graph.neighbors(node):
                if nb not in path:
                    p = path + [nb]
                    cost = route_length(graph, p, weight)
                    candidates.append((cost + heuristic(nb), cost, p))
                    explored += 1

        if not candidates:
            break

        # Trier et garder les k meilleurs
        candidates.sort(key=lambda x: x[0])
        beam = [p for _, _, p in candidates[:beam_width]]

    # Vérification finale
    goals = [p for p in beam if p[-1] == goal]
    if goals:
        p = min(goals, key=lambda x: route_length(graph, x, weight))
        return {"path": p, "cost": route_length(graph, p, weight), "explored": explored}

    return {"path": None, "cost": float("inf"), "explored": explored}
