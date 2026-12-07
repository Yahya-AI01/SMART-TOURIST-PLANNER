# algorithms/member5/backward_chaining.py
"""
Chaînage arrière : part du but et cherche les prémisses.
CORRECTION : visited est maintenant partagé entre appels récursifs
pour éviter les boucles infinies.
"""


def backward_chaining(goal, facts, rules, _visited=None):
    """
    Chaînage arrière (récursif).

    Paramètres
    ----------
    goal : str
        Fait à prouver.
    facts : set[str]
        Faits connus.
    rules : list[tuple[set[str], str]]
        Liste de (conditions, conclusion).
    _visited : set[str] | None
        Ensemble partagé des objectifs déjà traités (évite les cycles).

    Retour
    ------
    dict
        {"success": bool,
         "explanations": list[str]}
    """
    if _visited is None:
        _visited = set()

    facts = set(facts)
    explanations = []

    def _prove(target, visited):
        # Cas 1 : fait déjà connu
        if target in facts:
            explanations.append(f"Fait connu : {target}")
            return True

        # Cas 2 : déjà en cours → cycle, on échoue
        if target in visited:
            return False

        visited.add(target)

        # Cas 3 : chercher une règle qui conclut target
        for conditions, conclusion in rules:
            if conclusion != target:
                continue

            # Tenter de prouver toutes les conditions
            all_ok = True
            for cond in conditions:
                if not _prove(cond, visited):
                    all_ok = False
                    break

            if all_ok:
                explanations.append(
                    f"Règle : {set(conditions)} → {conclusion}"
                )
                return True

        return False

    success = _prove(goal, set(_visited))
    return {"success": success, "explanations": explanations}