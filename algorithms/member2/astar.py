# algorithms/member2/astar.py
"""
A* — A-Star (Chap2 p.56).
f(n) = g(n) + h(n).
"""

import heapq
import math
from itertools import count


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def make_heuristic(graph, goal):
    g_lat = graph.nodes[goal].get("lat")
    g_lon = graph.nodes[goal].get("lon")
    if g_lat is None or g_lon is None:
        return lambda n: 0.0

    def h(node):
        lat = graph.nodes[node].get("lat")
        lon = graph.nodes[node].get("lon")
        if lat is None or lon is None:
            return 0.0
        return haversine_km(lat, lon, g_lat, g_lon)
    return h


def astar(graph, start, goal, weight="distance_km"):
    if start not in graph or goal not in graph:
        return {"path": None, "cost": float("inf"), "explored": 0, "visited_nodes": []}

    if start == goal:
        return {"path": [start], "cost": 0.0, "explored": 1, "visited_nodes": [start]}

    h = make_heuristic(graph, goal)
    serial = count()
    heap = [(h(start), 0.0, next(serial), start, [start])]
    best_g = {start: 0.0}
    explored = 0
    visited_nodes = [start]  # NOUVEAU

    while heap:
        _, g, _, node, path = heapq.heappop(heap)

        if g > best_g.get(node, float("inf")):
            continue
        
        explored += 1
        visited_nodes.append(node)  # NOUVEAU

        if node == goal:
            return {
                "path": path,
                "cost": g,
                "explored": explored,
                "visited_nodes": visited_nodes,
            }

        for nb, attrs in graph[node].items():
            ng = g + float(attrs.get(weight, 1))
            if ng < best_g.get(nb, float("inf")):
                best_g[nb] = ng
                heapq.heappush(heap, (ng + h(nb), ng, next(serial), nb, path + [nb]))

    return {
        "path": None, 
        "cost": float("inf"), 
        "explored": explored, 
        "visited_nodes": visited_nodes
    }