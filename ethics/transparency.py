def explain_recommendation(criteria,weights,result):
    """Explique les critères et poids utilisés par le système."""
    lines=["Critères de décision :"]
    lines += [f"- {c} : {w:.0%}" for c,w in zip(criteria,weights)]
    lines += [f"Résultat : {result}","Les prix et disponibilités doivent être confirmés."]
    return "\n".join(lines)
