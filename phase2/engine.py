"""Inference engine. Terms are tuples: ("asks_for", "?x", "otp").
Variables start with '?'. A rule is {"head": term, "body": [terms], "id": "R1"}."""

def is_var(t):
    return isinstance(t, str) and t.startswith("?")

def unify(x, y, subst):
    """Return an extended substitution dict, or None if x and y cannot unify."""
    raise NotImplementedError

def substitute(term, subst):
    """Apply subst to a term."""
    raise NotImplementedError

def forward_chain(facts, rules):
    """Return (derived_facts, trace). trace records which rule fired and the substitution."""
    raise NotImplementedError

def backward_chain(goal, facts, rules, subst=None):
    """Prove goal. Return (True/False, substitution, proof_tree)."""
    raise NotImplementedError