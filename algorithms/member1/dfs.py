# algorithms/member1/dfs.py
"""
DFS — Depth-First Search (Chap2 p.43).
Explore une branche en profondeur. Ne garantit PAS l'optimalité.
"""


def dfs(graph, start, goal):
    """
    Recherche en profondeur (itérative).

    Retour
    ------
    dict
        {"path": list[str] | None,
         "cost": int,
         "explored": int,
         "visited_nodes": list[str]}  # NOUVEAU
    """
    if start not in graph or goal not in graph:
        return {"path": None, "cost": float("inf"), "explored": 0, "visited_nodes": []}

    if start == goal:
        return {"path": [start], "cost": 0, "explored": 1, "visited_nodes": [start]}

    stack = [[start]]
    seen = set()
    explored = 0
    visited_nodes = []  # NOUVEAU

    while stack:
        path = stack.pop()
        node = path[-1]

        if node in seen:
            continue
        seen.add(node)
        visited_nodes.append(node)  # NOUVEAU
        explored += 1

        if node == goal:
            return {
                "path": path,
                "cost": len(path) - 1,
                "explored": explored,
                "visited_nodes": visited_nodes,
            }

        for nb in reversed(list(graph.neighbors(node))):
            if nb not in seen:
                stack.append(path + [nb])

    return {
        "path": None, 
        "cost": float("inf"), 
        "explored": explored, 
        "visited_nodes": visited_nodes
    }