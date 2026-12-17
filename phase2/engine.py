def is_var(t):
    return isinstance(t, str) and t.startswith("?")

def walk(t, s):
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
    return {**s, v: t}         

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

def match_body(body, facts, subst):
    if not body:
        yield subst, []
        return
    first, rest = body[0], body[1:]
    for f in facts:
        s = unify(first, f, subst)
        if s is not None:
            for s2, used in match_body(rest, facts, s):
                yield s2, [f] + used

def forward_chain(facts, rules):
    known = set(facts)
    trace = []
    changed = True
    while changed:
        changed = False
        for rule in rules:
            for s, used in list(match_body(rule["body"], sorted(known), {})):
                new = substitute(rule["head"], s)
                if any(is_var(a) for a in new) or new in known:
                    continue            
                known.add(new)
                trace.append({"rule": rule["id"], "subst": s,
                              "used": used, "derived": new})
                changed = True
    return known, trace

def backward_chain(goal, facts, rules, subst=None):
    raise NotImplementedError