# algorithms/member5/resolution.py
"""
Résolution logique propositionnelle.
Vérifie qu'un circuit respecte les contraintes.
CORRECTION : resolve() retourne maintenant un set de frozensets (une clause par élément).
"""


def resolve(clause_a, clause_b):
    """
    Résout deux clauses sur leurs littéraux opposés.

    Exemple : {A, B} et {~A, C} → {B, C}.

    Retour
    ------
    set[frozenset[str]]
        Ensemble de clauses résolvantes.
    """
    resolvents = set()
    for lit in clause_a:
        # Littéral opposé
        opposite = lit[1:] if lit.startswith("~") else "~" + lit
        if opposite in clause_b:
            # Nouvelle clause = union des deux sans les littéraux résolus
            new_clause = (set(clause_a) - {lit}) | (set(clause_b) - {opposite})
            resolvents.add(frozenset(new_clause))
    return resolvents


def resolution_entails(clauses, query, max_rounds=500):
    """
    Vérifie si l'ensemble de clauses implique la requête (par réfutation).

    Paramètres
    ----------
    clauses : list[set[str]]
        Clauses de la base de connaissances.
    query : str
        Fait atomique à prouver.
    max_rounds : int
        Limite d'itérations.

    Retour
    ------
    bool
        True si la requête est prouvée.
    """
    # Base + négation de la requête
    known = {frozenset(c) for c in clauses}
    known.add(frozenset({"~" + query}))

    for _ in range(max_rounds):
        current = list(known)
        new_resolvents = set()

        # Résoudre toutes les paires
        for i in range(len(current)):
            for j in range(i + 1, len(current)):
                new_resolvents |= resolve(current[i], current[j])

        # Clause vide → contradiction → requête prouvée
        if frozenset() in new_resolvents:
            return True

        # Pas de progrès → on arrête
        if not new_resolvents or new_resolvents.issubset(known):
            return False

        known |= new_resolvents

    return False