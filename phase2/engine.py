"""Inference engine. Terms are tuples: ("asks_for", "?x", "otp").
Variables start with '?'. A rule is {"head": term, "body": [terms], "id": "R1"}."""

def is_var(t):
    return isinstance(t, str) and t.startswith("?")

def walk(t, s):
    """Follow variable bindings until an unbound var or a non-var."""
    while is_var(t) and t in s:
        t = s[t]
    return t

def occurs(v, t, s):
    t = walk(t, s)
    if t == v:
        return True
    if isinstance(t, tuple):
        return any(occurs(v, a, s) for a in t)
    return False

def _bind(v, t, s):
    if occurs(v, t, s):
        return None
    return {**s, v: t}          # new dict; never mutate the input

def unify(x, y, subst=None):
    if subst is None:
        subst = {}
    x, y = walk(x, subst), walk(y, subst)
    if x == y:
        return subst
    if is_var(x):
        return _bind(x, y, subst)
    if is_var(y):
        return _bind(y, x, subst)
    if isinstance(x, tuple) and isinstance(y, tuple):
        if len(x) != len(y):
            return None
        for a, b in zip(x, y):
            subst = unify(a, b, subst)
            if subst is None:
                return None
        return subst
    return None

def substitute(term, subst):
    term = walk(term, subst)
    if isinstance(term, tuple):
        return tuple(substitute(a, subst) for a in term)
    return term

def forward_chain(facts, rules):
    """Return (derived_facts, trace). trace records which rule fired and the substitution."""
    raise NotImplementedError

def backward_chain(goal, facts, rules, subst=None):
    """Prove goal. Return (True/False, substitution, proof_tree)."""
    raise NotImplementedError