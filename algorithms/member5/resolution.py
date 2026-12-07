"""Propositional resolution with normalized literals and tautology filtering."""


def normalize_literal(literal):
    """Collapse repeated negation markers (``~~A`` becomes ``A``)."""
    count = 0
    while literal.startswith("~"):
        count += 1
        literal = literal[1:]
    return ("~" if count % 2 else "") + literal


def negate_literal(literal):
    literal = normalize_literal(literal)
    return literal[1:] if literal.startswith("~") else "~" + literal


def _is_tautology(clause):
    return any(negate_literal(literal) in clause for literal in clause)


def resolve(clause_a, clause_b):
    """Return every non-tautological resolvent of two clauses."""
    clause_a = {normalize_literal(literal) for literal in clause_a}
    clause_b = {normalize_literal(literal) for literal in clause_b}
    resolvents = set()
    for literal in clause_a:
        opposite = negate_literal(literal)
        if opposite in clause_b:
            clause = (clause_a - {literal}) | (clause_b - {opposite})
            if not _is_tautology(clause):
                resolvents.add(frozenset(clause))
    return resolvents


def resolution_entails(clauses, query, max_rounds=500):
    """Return whether the clauses entail a (possibly negated) literal."""
    known = {
        normalized for clause in clauses
        if not _is_tautology(normalized := frozenset(normalize_literal(lit) for lit in clause))
    }
    known.add(frozenset({negate_literal(query)}))
    if any(not _is_tautology(clause) for clause in known if not clause):
        return True

    for _ in range(max_rounds):
        current = list(known)
        new_resolvents = set()
        for i in range(len(current)):
            for j in range(i + 1, len(current)):
                new_resolvents.update(resolve(current[i], current[j]))
        if frozenset() in new_resolvents:
            return True
        new_resolvents -= known
        if not new_resolvents:
            return False
        known.update(new_resolvents)
    return False
