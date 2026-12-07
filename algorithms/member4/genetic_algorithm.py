# algorithms/member4/genetic_algorithm.py
"""
Algorithme génétique (Chap2 p.84).
Population, sélection, croisement OX, mutation par échange.
"""

import random
from core.itinerary import route_length


def genetic_algorithm(
    graph,
    cities,
    population_size=30,
    generations=80,
    mutation_rate=0.15,
    seed=42,
    weight="distance_km",
):
    """
    Algorithme génétique pour l'ordre de visite.

    Paramètres
    ----------
    cities : list[str]
        Circuit de départ, ex. ['CASA', 'RABAT', 'FES', 'CASA'].
        Le premier et le dernier doivent être identiques.
    population_size : int
    generations : int
    mutation_rate : float
    seed : int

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

    def make_circuit():
        """Circuit aléatoire (permutation des étapes intermédiaires)."""
        x = middle[:]
        rng.shuffle(x)
        return [start] + x + [end]

    def score(circuit):
        return route_length(graph, circuit, weight)

    # Population initiale
    population = [make_circuit() for _ in range(population_size)]
    explored = 0
    history = []

    for _ in range(generations):
        # Tri par score croissant
        population.sort(key=score)
        explored += len(population)
        history.append(score(population[0]))

        # Élitisme : on garde les 2 meilleurs
        new_pop = population[:2]

        while len(new_pop) < population_size:
            # Sélection par tournoi (sur la moitié des meilleurs)
            half = max(2, len(population) // 2)
            p1, p2 = rng.sample(population[:half], 2)

            # Croisement OX simplifié
            child = p1[:]
            if len(child) > 3:
                i, j = sorted(rng.sample(range(1, len(child) - 1), 2))
                segment = p2[i:j]
                rest = [x for x in child[1:-1] if x not in segment]
                child = [start] + segment + rest + [end]

                # Mutation par échange
                if rng.random() < mutation_rate:
                    a, b = rng.sample(range(1, len(child) - 1), 2)
                    child[a], child[b] = child[b], child[a]

            new_pop.append(child)

        population = new_pop

    # Meilleur circuit final
    best = min(population, key=score)
    return {
        "path": best,
        "cost": score(best),
        "explored": explored,
        "history": history,
    }