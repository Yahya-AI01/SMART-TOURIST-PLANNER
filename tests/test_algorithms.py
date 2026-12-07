import math
import unittest

import networkx as nx

from algorithms.member1.bfs import bfs
from algorithms.member1.dfs import dfs
from algorithms.member1.ucs import ucs
from algorithms.member2.astar import astar, make_heuristic
from algorithms.member2.greedy import greedy
from algorithms.member2.ida_star import ida_star
from algorithms.member3.beam_search import beam_search
from algorithms.member3.hill_climbing import hill_climbing
from algorithms.member3.stochastic_hill_climbing import stochastic_hill_climbing
from algorithms.member4.genetic_algorithm import genetic_algorithm
from algorithms.member4.pso import pso
from algorithms.member4.simulated_annealing import simulated_annealing
from algorithms.member5.backward_chaining import backward_chaining
from algorithms.member5.forward_chaining import forward_chaining
from algorithms.member5.resolution import resolution_entails, resolve
from evaluation.benchmark import benchmark_all
from core.itinerary import build_itinerary_route, search_via_waypoints


def sample_graph():
    graph = nx.Graph()
    coords = {"A": (0, 0), "B": (0, 0.001), "C": (0.001, 0.001), "D": (0.001, 0)}
    for node, (lat, lon) in coords.items():
        graph.add_node(node, lat=lat, lon=lon)
    edges = [("A", "B", 4), ("B", "D", 3), ("A", "C", 2),
             ("C", "D", 2), ("B", "C", 1), ("A", "D", 10)]
    for a, b, distance in edges:
        graph.add_edge(a, b, distance_km=distance, duration_min=distance * 3,
                       weight=distance)
    return graph


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.graph = sample_graph()

    def test_ucs_astar_ida_star_optimality_and_visit_once(self):
        for function in (ucs, astar, ida_star):
            result = function(self.graph, "A", "D")
            self.assertEqual(result["cost"], 4)
            self.assertEqual(result["path"][0], "A")
            self.assertEqual(result["path"][-1], "D")
        for function in (ucs, astar):
            result = function(self.graph, "A", "D")
            self.assertEqual(result["visited_nodes"].count("A"), 1)

    def test_search_edge_cases_and_return_shapes(self):
        self.assertIsNone(ucs(self.graph, "missing", "A")["path"])
        self.assertEqual(astar(self.graph, "A", "A")["path"], ["A"])
        for result in (bfs(self.graph, "A", "D"), dfs(self.graph, "A", "D"),
                       greedy(self.graph, "A", "D"), beam_search(self.graph, "A", "D")):
            self.assertIsNotNone(result["path"])
            self.assertIn("explored", result)

    def test_duration_heuristic_units_and_unknown_weight(self):
        heuristic = make_heuristic(self.graph, "D", "duration_min")
        shortest = ida_star(self.graph, "A", "D", weight="duration_min")["cost"]
        self.assertLessEqual(heuristic("A"), shortest)
        self.assertEqual(make_heuristic(self.graph, "D", "other")("A"), 0.0)
        self.assertEqual(astar(self.graph, "A", "D", weight="duration_min")["cost"], 12)

    def test_search_algorithms_include_selected_waypoints(self):
        result = search_via_waypoints(bfs, self.graph, "A", "D", ["B"])
        self.assertEqual(result["path"], ["A", "B", "D"])
        self.assertEqual(result["cost"], 2)
        failed = search_via_waypoints(bfs, self.graph, "A", "D", ["missing"])
        self.assertIsNone(failed["path"])


class CircuitTests(unittest.TestCase):
    def setUp(self):
        self.graph = sample_graph()
        self.route = ["A", "B", "C", "D", "A"]

    def assert_circuit(self, result):
        path = result["path"]
        self.assertEqual(path[0], path[-1])
        self.assertCountEqual(path[1:-1], self.route[1:-1])

    def test_local_and_metaheuristic_circuits_remain_closed(self):
        cases = [
            hill_climbing(self.graph, self.route),
            stochastic_hill_climbing(self.graph, self.route),
            simulated_annealing(self.graph, self.route, iterations=30),
            genetic_algorithm(self.graph, self.route, population_size=8, generations=3),
            pso(self.graph, self.route, particles=8, iterations=3),
        ]
        for result in cases:
            self.assert_circuit(result)
            self.assertTrue(math.isfinite(result["cost"]))

    def test_short_local_routes_are_safe(self):
        short = ["A", "B", "A"]
        for function in (hill_climbing, stochastic_hill_climbing):
            self.assertEqual(function(self.graph, short)["path"], short)

    def test_itinerary_optimization_keeps_requested_destination(self):
        route = build_itinerary_route("A", "D", ["A", "B", "C", "D"])
        self.assertEqual(route, ["A", "B", "C", "D"])
        results = [
            hill_climbing(self.graph, route),
            stochastic_hill_climbing(self.graph, route),
            simulated_annealing(self.graph, route, iterations=20),
            genetic_algorithm(self.graph, route, population_size=8, generations=2),
            pso(self.graph, route, particles=8, iterations=2),
        ]
        for result in results:
            self.assertEqual(result["path"][0], "A")
            self.assertEqual(result["path"][-1], "D")


class LogicTests(unittest.TestCase):
    def test_forward_and_backward_chaining(self):
        facts = {"x", "c"}
        rules = [({"a", "b"}, "goal"), ({"x"}, "a"), ({"missing"}, "b"),
                 ({"a", "c"}, "goal")]
        self.assertIn("goal", forward_chaining(facts, rules)["facts"])
        result = backward_chaining("goal", facts, rules)
        self.assertTrue(result["success"])
        self.assertTrue(any("goal" in trace for trace in result["explanations"]))
        self.assertFalse(backward_chaining("absent", facts, rules)["success"])

    def test_resolution_normalizes_negation_and_drops_tautologies(self):
        self.assertTrue(resolution_entails([{"~A"}], "~A"))
        self.assertTrue(resolution_entails([{"A"}], "A"))
        self.assertFalse(resolution_entails([{"A"}], "~A"))
        self.assertEqual(resolve({"A", "B"}, {"~A", "~B"}), set())

    def test_benchmark_exercises_all_fifteen(self):
        graph = sample_graph()
        rows = benchmark_all(graph, "A", "D", ["A", "B", "C", "D", "A"],
                             facts={"x"}, rules=[({"x"}, "reservation_ok")],
                             clauses=[{"reservation_ok"}], query="reservation_ok")
        self.assertEqual(len(rows), 15)
        self.assertTrue(rows["error"].isna().all())


if __name__ == "__main__":
    unittest.main()
