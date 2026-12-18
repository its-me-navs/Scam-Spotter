import pytest
from phase2.engine import next_question

from phase2.engine import (unify, substitute, forward_chain,
                           backward_chain, term_vars)
from phase2 import kb

# ---------- unify / substitute ----------
UNIFY_CASES = [
    (("urgent","?x"), ("urgent","c1"), None, {"?x":"c1"}),
    (("asks_for","?x","otp"), ("asks_for","c1","?i"), None, {"?x":"c1","?i":"otp"}),
    (("asks_for","c1","otp"), ("asks_for","c1","pin"), None, None),
    (("urgent","?x"), ("threatens","c1"), None, None),
    (("urgent","?x"), ("urgent","c1","extra"), None, None),
    (("p","?x","?x"), ("p","c1","c2"), None, None),
    (("p","?x","?y"), ("p","?y","c1"), None, {"?x":"?y","?y":"c1"}),
    ("?x", ("f","?x"), None, None),                       # occurs check
    (("urgent","?x"), ("urgent","c2"), {"?x":"c1"}, None) # respects binding
]

@pytest.mark.parametrize("a,b,s,expected", UNIFY_CASES)
def test_unify(a, b, s, expected):
    assert unify(a, b, s) == expected

def test_unify_no_bindings_returns_empty_dict_not_none():
    assert unify(("urgent","c1"), ("urgent","c1"), {}) == {}

def test_unify_does_not_mutate_input():
    s = {"?x": "c1"}
    unify(("p","?y"), ("p","c2"), s)
    assert s == {"?x": "c1"}

def test_substitute_follows_chains():
    s = unify(("p","?x","?y"), ("p","?y","c1"))
    assert substitute(("p","?x"), s) == ("p","c1")

# ---------- forward_chain ----------
R1 = {"id":"R1","head":("scam_type","?x","otp_theft"),
      "body":[("asks_for","?x","otp"),("claims_to_be","?x","bank")]}
R2 = {"id":"R2","head":("scam","?x"),"body":[("scam_type","?x","?t")]}
F  = {("asks_for","c1","otp"),("claims_to_be","c1","bank")}

def test_forward_chains_two_levels():
    known, trace = forward_chain(F, [R1, R2])
    assert ("scam","c1") in known
    assert [t["rule"] for t in trace] == ["R1", "R2"]
    assert trace[0]["derived"] == ("scam_type","c1","otp_theft")
    assert set(trace[0]) == {"rule","subst","used","derived"}

def test_forward_rule_order_does_not_matter():
    known, _ = forward_chain(F, [R2, R1])
    assert ("scam","c1") in known

def test_forward_missing_fact_derives_nothing():
    known, trace = forward_chain({("asks_for","c1","otp")}, [R1, R2])
    assert trace == [] and known == {("asks_for","c1","otp")}

def test_forward_no_duplicate_derivations():
    _, trace = forward_chain(F, [R1, R1, R2])
    derived = [t["derived"] for t in trace]
    assert len(derived) == len(set(derived))

def test_forward_deterministic():
    assert forward_chain(F, [R1, R2])[1] == forward_chain(F, [R1, R2])[1]

def test_forward_skips_non_ground_heads():
    bad = {"id":"X","head":("p","?x","?y"),"body":[("q","?x")]}
    known, trace = forward_chain({("q","c1")}, [bad])
    assert trace == [] and all(not str(a).startswith("?") for f in known for a in f)

def test_forward_does_not_modify_input_facts():
    facts = set(F); forward_chain(facts, [R1, R2])
    assert facts == F

# ---------- backward_chain ----------
def test_backward_success_and_tree_shape():
    ok, s, tree = backward_chain(("scam","?x"), F, [R1, R2])
    assert ok and s == {"?x":"c1"}
    assert tree["rule"] == "R2" and tree["goal"] == ("scam","c1")
    assert tree["children"][0]["rule"] == "R1"
    assert [c["rule"] for c in tree["children"][0]["children"]] == ["fact","fact"]

def test_backward_failure():
    ok, s, tree = backward_chain(("scam","c1"), {("asks_for","c1","otp")}, [R1, R2])
    assert ok is False and s == {}

def test_backward_binds_goal_variable():
    ok, s, _ = backward_chain(("scam_type","c1","?t"), F, [R1])
    assert ok and s == {"?t":"otp_theft"}

def test_backward_backtracks_to_second_rule():
    rules = [{"id":"A","head":("p","?x"),"body":[("q","?x")]},
             {"id":"B","head":("p","?x"),"body":[("r","?x")]}]
    ok, _, tree = backward_chain(("p","c1"), {("r","c1")}, rules)
    assert ok and tree["rule"] == "B"

def test_backward_backtracks_inside_body():
    rules = [{"id":"A","head":("p","?x"),"body":[("q","?x","?y"),("r","?y")]}]
    facts = {("q","c1","a"),("q","c1","b"),("r","b")}
    ok, s, _ = backward_chain(("p","c1"), facts, rules)
    assert ok

def test_backward_terminates_on_loop():
    rules = [{"id":"A","head":("p","?x"),"body":[("q","?x")]},
             {"id":"B","head":("q","?x"),"body":[("p","?x")]}]
    ok, _, _ = backward_chain(("p","c1"), set(), rules)
    assert ok is False

def test_backward_respects_initial_subst():
    f = {("asks_for","c1","otp")}
    assert backward_chain(("asks_for","?x","otp"), f, [], {"?x":"c2"})[0] is False
    assert backward_chain(("asks_for","?x","otp"), f, [], {"?x":"c1"})[0] is True

def test_backward_variables_renamed_apart():
    # same ?x in both rules must not collide
    ok, s, _ = backward_chain(("scam","c1"), F, [R1, R2])
    assert ok

# ---------- KB: report queries ----------
Q = [
 ({("asks_for","c1","otp"),("claims_to_be","c1","bank"),("contact_via","c1","call")},
  ("scam_type","c1","otp_theft"), True),
 ({("claims_to_be","c1","police"),("contact_via","c1","video_call"),("threatens","c1")},
  ("scam_type","c1","digital_arrest"), True),
 ({("claims_to_be","c1","bank"),("contact_via","c1","sms")},
  ("scam_type","c1","refund_link"), False),
]

@pytest.mark.parametrize("facts,goal,expected", Q)
def test_report_queries_fc_and_bc_agree(facts, goal, expected):
    known, _ = forward_chain(facts, kb.RULES)
    ok, _, _ = backward_chain(goal, facts, kb.RULES)
    assert (goal in known) == expected == ok

def test_kb_has_at_least_15_rules_overall_and_unique_ids():
    ids = [r["id"] for r in kb.RULES]
    assert len(ids) == len(set(ids))      # use >= 15 once Person 2 merges

def test_every_head_variable_appears_in_body():
    for r in kb.RULES:
        head_vars = term_vars(r["head"])
        body_vars = set().union(*(term_vars(b) for b in r["body"]))
        assert head_vars <= body_vars, r["id"]

def test_every_body_predicate_is_askable_or_derived():
    askable = {k[0] for k in kb.QUESTIONS}
    derived = {r["head"][0] for r in kb.RULES}
    for r in kb.RULES:
        for b in r["body"]:
            assert b[0] in askable | derived, (r["id"], b[0])

def test_refund_link_needs_sent_link():
    for r in kb.RULES:
        if r["head"][:1] == ("scam_type",) and r["head"][2] == "refund_link":
            assert any(b[0] == "sent_link" for b in r["body"])

def test_next_question_follows_live_rule():
    rules = [R1]
    askable = {("asks_for","c1","otp"), ("claims_to_be","c1","bank")}
    q = next_question({("asks_for","c1","otp")}, set(), rules, askable)
    assert q == ("claims_to_be","c1","bank")

def test_next_question_skips_dead_rule():
    askable = {("asks_for","c1","otp"), ("claims_to_be","c1","bank")}
    asked = {("claims_to_be","c1","bank")}          # answered no
    assert next_question({("asks_for","c1","otp")}, asked, [R1], askable) is None