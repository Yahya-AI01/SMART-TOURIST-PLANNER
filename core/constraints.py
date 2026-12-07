def check_constraints(days, budget_mad, max_days, max_budget, cities=None):
    """Retourne un booléen et les motifs d'invalidation."""
    errors=[]
    if days <= 0 or days > max_days: errors.append("Durée hors limite.")
    if budget_mad < 0 or budget_mad > max_budget: errors.append("Budget hors limite.")
    if cities is not None and len(set(cities)) < 2: errors.append("Choisir au moins deux villes.")
    return not errors, errors
