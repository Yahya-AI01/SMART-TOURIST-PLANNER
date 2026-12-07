# algorithms/member3/hill_climbing.py
"""
Hill Climbing (recherche locale).
Améliore un circuit par échanges de villes. Peut rester bloqué en optimum local.
"""

from core.itinerary import route_length


def hill_climbing(graph, route, max_iterations=300, weight="distance_km"):
    """
    Hill Climbing déterministe.

    Paramètres
    ----------
    route : list[str]
        Circuit initial, ex. ['CASA', 'RABAT', 'FES', 'CASA'].
    max_iterations : int
        Nombre maximum d'itérations.

    Retour
    ------
    dict
        {"path": list[str],
         "cost": float,
         "explored": int,
         "history": list[float]}
    """
    current = route[:]
    cost = route_length(graph, current, weight)
    explored = 0
    history = [cost]

    if len(current) < 4:
        return {"path": current, "cost": cost, "explored": explored, "history": history}

    for _ in range(max_iterations):
        best = current
        best_cost = cost

        # Évaluation de tous les échanges (i, j)
        for i in range(1, len(current) - 1):
            for j in range(i + 1, len(current) - 1):
                cand = current[:]
                cand[i], cand[j] = cand[j], cand[i]
                c = route_length(graph, cand, weight)
                explored += 1
                if c < best_cost:
                    best, best_cost = cand, c

        # Aucun voisin meilleur → optimum local
        if best_cost >= cost:
            break

        current, cost = best, best_cost
        history.append(cost)

    return {
        "path": current,
        "cost": cost,
        "explored": explored,
        "history": history,
    }
