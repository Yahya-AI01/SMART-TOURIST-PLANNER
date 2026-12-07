"""Discrete particle swarm optimization for closed route permutations."""

import random

from core.itinerary import route_length


def _swaps_toward(current, target):
    """Build swaps that transform a route's interior into the target order."""
    working = current[:]
    swaps = []
    for index in range(1, len(working) - 1):
        if working[index] == target[index]:
            continue
        other = working.index(target[index], index + 1, len(working) - 1)
        swaps.append((index, other))
        working[index], working[other] = working[other], working[index]
    return swaps


def pso(graph, cities, particles=25, iterations=80, seed=42, weight="distance_km"):
    """Optimize a closed circuit using personal/global best attraction and swaps."""
    if len(cities) < 2:
        return {"path": cities[:], "cost": float("inf"), "explored": 0, "history": []}

    rng = random.Random(seed)
    start, end = cities[0], cities[-1]
    middle = cities[1:-1]
    if not middle:
        return {"path": cities[:], "cost": route_length(graph, cities, weight), "explored": 1, "history": []}
    if particles <= 0:
        return {"path": cities[:], "cost": route_length(graph, cities, weight), "explored": 0, "history": []}

    swarm = []
    for _ in range(particles):
        interior = middle[:]
        rng.shuffle(interior)
        swarm.append([start] + interior + [end])

    score = lambda route: route_length(graph, route, weight)
    personal_best = [route[:] for route in swarm]
    personal_cost = [score(route) for route in swarm]
    best_index = min(range(particles), key=personal_cost.__getitem__)
    best, best_cost = personal_best[best_index][:], personal_cost[best_index]
    explored = particles
    history = [best_cost]

    for _ in range(iterations):
        for index, particle in enumerate(swarm):
            # Each velocity is a sequence of swaps toward pbest and gbest.
            for target, probability in ((personal_best[index], 0.75), (best, 0.55)):
                if rng.random() < probability:
                    for swap in _swaps_toward(particle, target):
                        if rng.random() < 0.7:
                            a, b = swap
                            particle[a], particle[b] = particle[b], particle[a]

            # A small stochastic component keeps the swarm exploring.
            if len(particle) > 3 and rng.random() < 0.15:
                a, b = rng.sample(range(1, len(particle) - 1), 2)
                particle[a], particle[b] = particle[b], particle[a]

            cost = score(particle)
            explored += 1
            if cost < personal_cost[index]:
                personal_best[index] = particle[:]
                personal_cost[index] = cost
            if cost < best_cost:
                best, best_cost = particle[:], cost
        history.append(best_cost)

    return {"path": best, "cost": best_cost, "explored": explored, "history": history}
