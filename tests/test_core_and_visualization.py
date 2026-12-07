import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import networkx as nx
import pandas as pd
import requests
import folium

from core.constraints import check_constraints
from core.cost_function import itinerary_cost, normalize
from core.data_filter import filter_attractions
from core.graph_builder import load_graph
from core.itinerary import route_length
from visualization.charts import _node_coordinate, _osrm_edge_geometry, show_path_comparison_map
from visualization.graph import graph_figure


class CoreTests(unittest.TestCase):
    def test_route_length_rejects_missing_or_invalid_edges(self):
        graph = nx.Graph()
        graph.add_edge("a", "b", distance_km=2)
        self.assertEqual(route_length(graph, ["a", "b"]), 2)
        self.assertTrue(math.isinf(route_length(graph, ["a", "c"])))
        graph["a"]["b"]["distance_km"] = float("nan")
        self.assertTrue(math.isinf(route_length(graph, ["a", "b"])))

    def test_graph_builder_handles_nan_and_zero_coordinates(self):
        with tempfile.TemporaryDirectory() as temp:
            cities = Path(temp) / "cities.csv"
            routes = Path(temp) / "routes.csv"
            pd.DataFrame([{"city_id": "zero", "latitude": 0, "longitude": 0},
                          {"city_id": "bad", "latitude": float("nan"), "longitude": 4}]).to_csv(cities, index=False)
            pd.DataFrame([{"origin": "zero", "destination": "bad", "distance_km": 1,
                           "duration_min": 2},
                          {"origin": "bad", "destination": "zero", "distance_km": float("nan"),
                           "duration_min": 2}]).to_csv(routes, index=False)
            graph = load_graph(routes, cities)
        self.assertEqual(graph.nodes["zero"]["lat"], 0)
        self.assertIsNone(graph.nodes["bad"]["lat"])
        self.assertEqual(graph.number_of_edges(), 1)

    def test_constraints_cost_and_filter_handle_invalid_inputs(self):
        self.assertFalse(check_constraints(float("nan"), 5, 10, 100)[0])
        self.assertEqual(normalize(float("nan"), 2), 0)
        self.assertTrue(math.isfinite(itinerary_cost(float("nan"), 1, 2)))
        self.assertTrue(math.isfinite(itinerary_cost(1, 1, 1, preference_penalty=float("nan"))))
        self.assertEqual(len(filter_attractions(pd.DataFrame({"name": ["x"]}))), 0)
        valid = filter_attractions(pd.DataFrame({"name": ["museum"], "category": ["museum"]}))
        self.assertEqual(len(valid), 1)


class MapTests(unittest.TestCase):
    def test_zero_coordinates_are_valid(self):
        graph = nx.Graph()
        graph.add_node("origin", lat=0, lon=0)
        self.assertEqual(_node_coordinate(graph, "origin"), (0.0, 0.0))

    def test_comparison_map_keeps_overlapping_routes_selectable_by_algorithm(self):
        graph = nx.Graph()
        graph.add_node("a", lat=0, lon=0)
        graph.add_node("b", lat=1, lon=1)
        path = ["a", "b"]
        # Each algorithm retains an independent legend layer without shifted paths.
        with patch("visualization.charts.st_folium") as render, \
                patch("visualization.charts._osrm_edge_geometry", return_value=None):
            show_path_comparison_map(graph, {"BFS": path, "UCS": path, "A*": path})
            map_object = render.call_args.args[0]
        layer_names = [child.layer_name for child in map_object._children.values()
                       if isinstance(child, folium.FeatureGroup)]
        self.assertEqual(layer_names, ["BFS", "UCS", "A*"])
        self.assertTrue(any(isinstance(child, folium.LayerControl)
                           for child in map_object._children.values()))

    def test_osrm_geometry_and_offline_fallback_shape(self):
        response = type("Response", (), {
            "raise_for_status": lambda self: None,
            "json": lambda self: {"routes": [{"geometry": {"coordinates": [[0, 0], [1, 1]]}}]},
        })()
        _osrm_edge_geometry.cache_clear()
        with patch("visualization.charts.requests.get", return_value=response):
            self.assertEqual(_osrm_edge_geometry((0.0, 0.0), (1.0, 1.0)), ((0.0, 0.0), (1.0, 1.0)))
        _osrm_edge_geometry.cache_clear()
        with patch("visualization.charts.requests.get", side_effect=requests.ConnectionError("offline")):
            self.assertIsNone(_osrm_edge_geometry((2.0, 2.0), (3.0, 3.0)))

    def test_graph_plot_skips_nan_and_missing_route_endpoints(self):
        cities = pd.DataFrame([{"city_id": "a", "name": "A", "latitude": 0, "longitude": 0},
                               {"city_id": "b", "name": "B", "latitude": 1, "longitude": 1},
                               {"city_id": "bad", "name": "Bad", "latitude": float("nan"), "longitude": 2}])
        routes = pd.DataFrame([{"origin": "a", "destination": "b", "distance_km": 2},
                               {"origin": "a", "destination": "bad", "distance_km": 3}])
        figure = graph_figure(cities, routes)
        self.assertEqual(len(figure.data), 2)


if __name__ == "__main__":
    unittest.main()
