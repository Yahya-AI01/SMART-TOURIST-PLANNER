"""Comparable timing helpers for route search, route optimization, and logic."""

import time

import pandas as pd

from algorithms.member1.bfs import bfs
from algorithms.member1.dfs import dfs
from algorithms.member1.ucs import ucs
from algorithms.member2.astar import astar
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
from algorithms.member5.resolution import resolution_entails
from evaluation.metrics import run_and_measure


def compare_basic_search(graph, start, goal):
    """Compare BFS, DFS and UCS on the same graph and endpoints."""
    rows = []
    for name, function in (("BFS", bfs), ("DFS", dfs), ("UCS", ucs)):
        result = run_and_measure(function, graph, start, goal)
        rows.append({"algorithm": name, "path": " -> ".join(result["path"] or []),
                     "cost": result["cost"], "explored": result["explored"],
                     "execution_seconds": result["execution_seconds"]})
    return pd.DataFrame(rows)


def benchmark_all(graph, start, goal, route, facts=None, rules=None,
                  clauses=None, query="reservation_ok", weight="distance_km"):
    """Run all 15 algorithms on consistent search, circuit, and logic fixtures.

    Each family gets the same inputs and weight for every member. Logic methods
    use the same fact/rule base (and resolution the same clause/query pair).
    Exceptions are represented in the result row so one bad case cannot hide
    the remaining measurements.
    """
    facts, rules = set(facts or ()), list(rules or ())
    clauses = list(clauses or ())
    searchers = (("BFS", bfs), ("DFS", dfs), ("UCS", ucs), ("A*", astar),
                 ("Greedy", greedy), ("IDA*", ida_star))
    optimizers = (("Hill Climbing", hill_climbing),
                  ("Stochastic Hill Climbing", stochastic_hill_climbing),
                  ("Beam Search", None), ("Simulated Annealing", simulated_annealing),
                  ("Genetic Algorithm", genetic_algorithm), ("PSO", pso))
    logic = (("Forward Chaining", lambda: forward_chaining(facts, rules)),
             ("Backward Chaining", lambda: backward_chaining(query, facts, rules)),
             ("Resolution", lambda: resolution_entails(clauses, query)))
    specs = []
    for name, fn in searchers:
        call = (lambda fn=fn: fn(graph, start, goal)) if name in {"BFS", "DFS"} else (
            lambda fn=fn: fn(graph, start, goal, weight=weight))
        specs.append((name, "path", call))
    for name, fn in optimizers:
        call = (lambda: beam_search(graph, start, goal, weight=weight)) if fn is None else (
            lambda fn=fn: fn(graph, route, weight=weight))
        specs.append((name, "circuit", call))
    specs.extend((name, "logic", call) for name, call in logic)

    results = []
    for name, category, call in specs:
        started = time.perf_counter()
        try:
            value = call()
            error = None
        except Exception as exc:  # keep the rest of the benchmark useful
            value, error = None, f"{type(exc).__name__}: {exc}"
        results.append({"algorithm": name, "category": category, "result": value,
                        "execution_seconds": time.perf_counter() - started,
                        "error": error})
    return pd.DataFrame(results)


def default_experiment():
    """Return reproducible experiment defaults."""
    return {"repetitions": 10, "seed": 42,
            "rule": "same graph and constraints for each algorithm family"}
