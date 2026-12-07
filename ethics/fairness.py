def diversity_score(visited_categories,desired_categories):
    """Part des catégories demandées qui sont représentées."""
    desired=set(desired_categories)
    return 1.0 if not desired else len(set(visited_categories)&desired)/len(desired)
