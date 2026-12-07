# algorithms/member4/simulated_annealing.py
"""
Recuit simulé (Chap2 p.84).
Accepte parfois une solution moins bonne pour éviter les optima locaux.
"""

import math
import random
from core.itinerary import route_length


def simulated_annealing(
    graph,
    route,
    temperature=1000.0,
    cooling=0.995,
    iterations=1500,
    seed=42,
    weight="distance_km",
):
    """
    Recuit simulé.

    Paramètres
    ----------
    route : list[str]
        Circuit initial.
    temperature : float
        Température initiale (contrôle l'acceptation).
    cooling : float
        Facteur de refroidissement (0 < cooling < 1).
    iterations : int
        Nombre d'itérations (1500 = bon compromis vitesse/qualité).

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
    current_cost = route_length(graph, current, weight)
    best, best_cost = current[:], current_cost
    explored = 0
    history = [best_cost]

    for _ in range(iterations):
        if len(current) < 4:
            break

        # Voisin par échange de deux villes
        i, j = rng.sample(range(1, len(current) - 1), 2)
        candidate = current[:]
        candidate[i], candidate[j] = candidate[j], candidate[i]
        cost = route_length(graph, candidate, weight)
        explored += 1
        delta = cost - current_cost

        # Acceptation : amélioration OU probabilité exp(-delta/T)
        if delta < 0 or rng.random() < math.exp(-delta / max(temperature, 1e-12)):
            current, current_cost = candidate, cost

        # Mise à jour du meilleur global
        if current_cost < best_cost:
            best, best_cost = current[:], current_cost

        temperature *= cooling
        history.append(best_cost)

        # Arrêt si refroidissement suffisant
        if temperature < 1e-8:
            break

    return {
        "path": best,
        "cost": best_cost,
        "explored": explored,
        "history": history,
    }