# algorithms/member2/greedy.py
"""
Greedy Best-First Search (Chap2 p.56).
Utilise uniquement h(n). Rapide mais NON optimal.
"""

import heapq
from itertools import count
from algorithms.member2.astar import make_heuristic


def greedy(graph, start, goal, weight="distance_km"):
    """
    Recherche gloutonne best-first.

    Retour
    ------
    dict
        {"path": list[str] | None,
         "cost": float,
         "explored": int}
    """
    if start not in graph or goal not in graph:
        return {"path": None, "cost": float("inf"), "explored": 0, "visited_nodes": []}

    if start == goal:
        return {"path": [start], "cost": 0.0, "explored": 1, "visited_nodes": [start]}

    h = make_heuristic(graph, goal, weight)
    serial = count()
    heap = [(h(start), next(serial), start, [start])]
    seen = set()
    visited_nodes = []
    explored = 0

    while heap:
        _, _, node, path = heapq.heappop(heap)

        if node in seen:
            continue
        seen.add(node)
        visited_nodes.append(node)
        explored += 1

        if node == goal:
            # On calcule le coût réel du chemin trouvé (pas optimal)
            cost = 0.0
            for a, b in zip(path, path[1:]):
                cost += float(graph[a][b].get(weight, 1))
            return {"path": path, "cost": cost, "explored": explored, "visited_nodes": visited_nodes}

        for nb in graph.neighbors(node):
            if nb not in seen:
                heapq.heappush(
                    heap,
                    (h(nb), next(serial), nb, path + [nb]),
                )

    return {"path": None, "cost": float("inf"), "explored": explored, "visited_nodes": visited_nodes}
