# algorithms/member2/ida_star.py
"""
IDA* — Iterative Deepening A* (extension pédagogique).
DFS avec seuils croissants sur f = g + h.
Mémoire linéaire, mais peut être lent.
"""

from algorithms.member2.astar import make_heuristic


def ida_star(graph, start, goal, weight="distance_km"):
    """
    Recherche IDA*.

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
    total_explored = 0
    visited_nodes = []
    FOUND = object()

    def visit(node, g, bound, path):
        """
        DFS récursif avec seuil.
        Retourne FOUND si trouvé, sinon le nouveau seuil minimal.
        """
        nonlocal total_explored
        f = g + h(node)
        if f > bound:
            return f
        total_explored += 1
        visited_nodes.append(node)
        if node == goal:
            return FOUND

        minimum = float("inf")
        for nb, attrs in graph[node].items():
            if nb in path:
                continue
            path.append(nb)
            result = visit(nb, g + float(attrs.get(weight, 1)), bound, path)
            if result is FOUND:
                return FOUND
            if result < minimum:
                minimum = result
            path.pop()
        return minimum

    bound = h(start)
    path = [start]

    # Boucle des seuils
    while True:
        result = visit(start, 0.0, bound, path)
        if result is FOUND:
            cost = 0.0
            for a, b in zip(path, path[1:]):
                cost += float(graph[a][b].get(weight, 1))
            return {"path": path[:], "cost": cost, "explored": total_explored,
                    "visited_nodes": visited_nodes}
        if result == float("inf"):
            return {"path": None, "cost": float("inf"), "explored": total_explored,
                    "visited_nodes": visited_nodes}
        bound = result
