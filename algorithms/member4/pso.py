# algorithms/member4/pso.py
"""
PSO discret (adaptation pédagogique au problème de permutation).
Chaque particule est un circuit ; les mises à jour se font par swaps.
"""

import random
from core.itinerary import route_length


def pso(
    graph,
    cities,
    particles=25,
    iterations=80,
    seed=42,
    weight="distance_km",
):
    """
    PSO discretisé.

    Paramètres
    ----------
    cities : list[str]
        Circuit de départ (premier = dernier = start).
    particles : int
        Taille de l'essaim.
    iterations : int

    Retour
    ------
    dict
        {"path": list[str],
         "cost": float,
         "explored": int,
         "history": list[float]}
    """
    if len(cities) < 2:
        return {
            "path": cities,
            "cost": float("inf"),
            "explored": 0,
            "history": [],
        }

    rng = random.Random(seed)
    start, end = cities[0], cities[-1]
    middle = cities[1:-1]

    if not middle:
        return {
            "path": cities[:],
            "cost": route_length(graph, cities, weight),
            "explored": 1,
            "history": [],
        }

    # Initialisation de l'essaim
    swarm = []
    for _ in range(particles):
        x = middle[:]
        rng.shuffle(x)
        swarm.append([start] + x + [end])

    # Meilleure solution globale
    best = min(swarm, key=lambda p: route_length(graph, p, weight))[:]
    best_cost = route_length(graph, best, weight)
    explored = particles
    history = [best_cost]

    for _ in range(iterations):
        for idx, p in enumerate(swarm):
            # Mutation aléatoire (avec probabilité 0.7)
            if len(p) > 3 and rng.random() < 0.7:
                i, j = rng.sample(range(1, len(p) - 1), 2)
                p[i], p[j] = p[j], p[i]

            cost = route_length(graph, p, weight)
            explored += 1

            # Mise à jour du meilleur global
            if cost < best_cost:
                best = p[:]
                best_cost = cost

        history.append(best_cost)

    return {
        "path": best,
        "cost": best_cost,
        "explored": explored,
        "history": history,
    }