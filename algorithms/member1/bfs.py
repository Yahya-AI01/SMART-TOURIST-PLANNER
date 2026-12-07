# algorithms/member1/bfs.py
"""
BFS — Breadth-First Search (Chap2 p.43).
Trouve le chemin avec le MOINS d'arêtes.
Optimal en nombre d'étapes si tous les coûts sont égaux.
"""

from collections import deque


def bfs(graph, start, goal):
    """
    Recherche en largeur.

    Retour
    ------
    dict
        {"path": list[str] | None,
         "cost": int (nombre d'arêtes),
         "explored": int,
         "visited_nodes": list[str]}  # NOUVEAU : toutes les villes explorées
    """
    if start not in graph or goal not in graph:
        return {"path": None, "cost": float("inf"), "explored": 0, "visited_nodes": []}

    if start == goal:
        return {"path": [start], "cost": 0, "explored": 1, "visited_nodes": [start]}

    queue = deque([[start]])
    seen = {start}
    visited_nodes = [start]  # NOUVEAU : trace des explorations
    explored = 0

    while queue:
        path = queue.popleft()
        node = path[-1]
        explored += 1

        if node == goal:
            return {
                "path": path,
                "cost": len(path) - 1,
                "explored": explored,
                "visited_nodes": visited_nodes,  # NOUVEAU
            }

        for nb in graph.neighbors(node):
            if nb not in seen:
                seen.add(nb)
                visited_nodes.append(nb)  # NOUVEAU
                queue.append(path + [nb])

    return {
        "path": None, 
        "cost": float("inf"), 
        "explored": explored, 
        "visited_nodes": visited_nodes
    }