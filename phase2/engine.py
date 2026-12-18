import itertools

_counter = itertools.count(1)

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

def term_vars(t):
    if is_var(t):
        return {t}
    if isinstance(t, tuple):
        return set().union(*(term_vars(a) for a in t)) if t else set()
    return set()

def rename(rule):
    """Fresh variable names per use, so '?x' in two rules never clash."""
    n = next(_counter)
    def r(t):
        if is_var(t):
            return f"{t}#{n}"
        if isinstance(t, tuple):
            return tuple(r(a) for a in t)
        return t
    head, body = r(rule["head"]), [r(b) for b in rule["body"]]
    vs = term_vars(head).union(*(term_vars(b) for b in body))
    return {"id": rule["id"], "head": head, "body": body, "vars": vs}

MAX_DEPTH = 25

def _prove(goal, facts, rules, subst, stack, depth):
    """Yield (subst, node) for every way to prove goal."""
    g = substitute(goal, subst)
    if depth > MAX_DEPTH or g in stack:      # loop guard
        return
    for f in facts:
        s = unify(g, f, subst)
        if s is not None:
            yield s, {"goal": g, "rule": "fact", "vars": set(), "children": []}
    for rule in rules:
        r = rename(rule)
        s = unify(g, r["head"], subst)
        if s is None:
            continue
        for s2, kids in _prove_all(r["body"], facts, rules, s, stack + [g], depth + 1):
            yield s2, {"goal": g, "rule": r["id"], "vars": r["vars"], "children": kids}

def _prove_all(goals, facts, rules, subst, stack, depth):
    """Prove a list of goals in order; backtracks through the generators."""
    if not goals:
        yield subst, []
        return
    for s, node in _prove(goals[0], facts, rules, subst, stack, depth):
        for s2, rest in _prove_all(goals[1:], facts, rules, s, stack, depth):
            yield s2, [node] + rest

def _finalize(node, s):
    """Apply the final substitution so every node shows resolved values."""
    node["goal"] = substitute(node["goal"], s)
    vs = node.pop("vars")
    node["subst"] = {v.split("#")[0]: substitute(v, s) for v in sorted(vs)}
    for c in node["children"]:
        _finalize(c, s)

def backward_chain(goal, facts, rules, subst=None):
    """Return (ok, subst, proof). subst covers only the goal's own variables."""
    facts = sorted(set(facts))
    for s, node in _prove(goal, facts, rules, dict(subst or {}), [], 0):
        _finalize(node, s)
        return True, {v: substitute(v, s) for v in term_vars(goal)}, node
    return False, {}, {"goal": goal, "rule": None, "subst": {}, "children": []}

def print_tree(n, indent=0):
    print("  " * indent + f"{n['goal']}  [{n['rule']}] {n['subst'] or ''}")
    for c in n["children"]:
        print_tree(c, indent + 1)

def next_question(facts, asked, rules, askable, entity="c1"):
    """Pick the next fact to ask about, or None.
    facts: known true facts (ground). asked: ground facts already asked (yes or no).
    askable: ground facts the bot is able to ask about.
    Ranks unfired rules by how many body terms are already known."""
    known = set(facts)
    best = None                      # (known_count, -missing, fact)
    for rule in rules:
        body = [substitute(b, {"?x": entity}) for b in rule["body"]]
        missing = []
        ok = True
        for b in body:
            if any(unify(b, f, {}) is not None for f in known):
                continue
            if b in askable and b not in asked:
                missing.append(b)
            elif b in askable:       # asked and answered "no": rule is dead
                ok = False
                break
            else:                    # derived predicate, not askable directly
                continue
        if not ok or not missing:
            continue
        have = len(body) - len(missing)
        key = (have, -len(missing))
        if best is None or key > best[0]:
            best = (key, missing[0])
    return best[1] if best else None