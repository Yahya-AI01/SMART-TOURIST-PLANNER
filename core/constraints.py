import math


def check_constraints(days, budget_mad, max_days, max_budget, cities=None):
    """Validate trip duration, budget, and number of distinct cities."""
    errors = []
    try:
        valid_days = math.isfinite(float(days)) and 0 < float(days) <= float(max_days)
    except (TypeError, ValueError):
        valid_days = False
    if not valid_days:
        errors.append("Durée hors limite.")
    try:
        valid_budget = math.isfinite(float(budget_mad)) and 0 <= float(budget_mad) <= float(max_budget)
    except (TypeError, ValueError):
        valid_budget = False
    if not valid_budget:
        errors.append("Budget hors limite.")
    if cities is not None and len(set(cities)) < 2:
        errors.append("Choisir au moins deux villes.")
    return not errors, errors
