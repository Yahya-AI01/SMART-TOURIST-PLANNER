# algorithms/member5/forward_chaining.py
"""
Chaînage avant : part des faits connus et applique les règles.
Utilisé pour vérifier les contraintes touristiques.
"""


def forward_chaining(facts, rules):
    """
    Chaînage avant.

    Paramètres
    ----------
    facts : set[str]
        Faits initiaux, ex. {'budget_limite', 'duree_3j'}.
    rules : list[tuple[set[str], str]]
        Liste de (conditions, conclusion).

    Retour
    ------
    dict
        {"facts": set[str] (tous les faits déduits),
         "explanations": list[str]}
    """
    known = set(facts)
    explanations = []
    changed = True

    # Boucle jusqu'à stabilité
    while changed:
        changed = False
        for conditions, conclusion in rules:
            # Si conditions déjà satisfaites et conclusion absente
            if set(conditions).issubset(known) and conclusion not in known:
                known.add(conclusion)
                explanations.append(
                    f"Règle : {set(conditions)} → {conclusion}"
                )
                changed = True

    return {"facts": known, "explanations": explanations}