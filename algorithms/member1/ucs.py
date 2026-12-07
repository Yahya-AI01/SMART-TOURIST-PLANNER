# algorithms/member1/ucs.py
"""
UCS — Uniform Cost Search (Dijkstra, Chap2 p.43).
Développe le chemin de coût cumulé minimal.
Optimal si les poids sont non négatifs.
"""

import heapq
from itertools import count


def ucs(graph, start, goal, weight="distance_km"):
    """
    Recherche de coût uniforme.

    Retour
    ------
    dict
        {"path": list[str] | None,
         "cost": float,
         "explored": int,
         "visited_nodes": list[str]}  # NOUVEAU
    """
    if start not in graph or goal not in graph:
        return {"path": None, "cost": float("inf"), "explored": 0, "visited_nodes": []}

    if start == goal:
        return {"path": [start], "cost": 0.0, "explored": 1, "visited_nodes": [start]}

    serial = count()
    heap = [(0.0, next(serial), start, [start])]
    best = {start: 0.0}
    explored = 0
    visited_nodes = [start]  # NOUVEAU

    while heap:
        cost, _, node, path = heapq.heappop(heap)

        if cost > best.get(node, float("inf")):
            continue

        explored += 1
        visited_nodes.append(node)  # NOUVEAU : on note qu'on a ouvert ce nœud

        if node == goal:
            return {
                "path": path,
                "cost": cost,
                "explored": explored,
                "visited_nodes": visited_nodes,
            }

        for nb, attrs in graph[node].items():
            new_cost = cost + float(attrs.get(weight, 1))
            if new_cost < best.get(nb, float("inf")):
                best[nb] = new_cost
                heapq.heappush(heap, (new_cost, next(serial), nb, path + [nb]))

    return {
        "path": None, 
        "cost": float("inf"), 
        "explored": explored, 
        "visited_nodes": visited_nodes
    }