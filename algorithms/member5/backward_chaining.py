"""Backward chaining with branch-local traces and successful-goal caching."""


def backward_chaining(goal, facts, rules, _visited=None):
    """Prove ``goal`` from facts and Horn-style rules."""
    known = set(facts)
    active = set(_visited or ())
    cache = {}

    def prove(target):
        if target in known:
            return True, [f"Fait connu : {target}"]
        if target in cache:
            return cache[target]
        if target in active:
            return False, []

        active.add(target)
        try:
            for conditions, conclusion in rules:
                if conclusion != target:
                    continue
                trace = []
                for condition in conditions:
                    success, subtrace = prove(condition)
                    if not success:
                        break
                    trace.extend(subtrace)
                else:
                    trace.append(f"Règle : {set(conditions)} → {conclusion}")
                    known.add(target)
                    cache[target] = (True, trace)
                    return cache[target]
        finally:
            active.remove(target)

        return False, []

    success, explanations = prove(goal)
    return {"success": success, "explanations": explanations if success else []}
