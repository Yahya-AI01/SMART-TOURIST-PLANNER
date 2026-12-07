# algorithms/member3/stochastic_hill_climbing.py
"""
Stochastic Hill Climbing.
Choisit aléatoirement un voisin meilleur que la solution courante.
"""

import random
from core.itinerary import route_length


def stochastic_hill_climbing(
    graph, route, max_iterations=300, seed=42, weight="distance_km"
):
    """
    Hill Climbing stochastique.

    Retour
    ------
    dict
        {"path": list[str],
         "cost": float,
         "explored": int,
         "history": list[float]}
    """
    rng = random.Random(seed)
    current = route[:]
    cost = route_length(graph, current, weight)
    explored = 0
    history = [cost]

    if len(current) < 4:
        return {"path": current, "cost": cost, "explored": explored, "history": history}

    for _ in range(max_iterations):
        better = []

        # Collecte des voisins améliorants
        for i in range(1, len(current) - 1):
            for j in range(i + 1, len(current) - 1):
                cand = current[:]
                cand[i], cand[j] = cand[j], cand[i]
                c = route_length(graph, cand, weight)
                explored += 1
                if c < cost:
                    better.append((cand, c))

        if not better:
            break

        # Choix aléatoire parmi les améliorants
        current, cost = rng.choice(better)
        history.append(cost)

    return {
        "path": current,
        "cost": cost,
        "explored": explored,
        "history": history,
    }
