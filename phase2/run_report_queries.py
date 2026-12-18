from phase2.engine import forward_chain, backward_chain, print_tree
from phase2 import kb

Q = {
 "Q1": ({("asks_for","c1","otp"),("claims_to_be","c1","bank"),("contact_via","c1","call")},
        ("scam_type","c1","otp_theft")),
 "Q2": ({("claims_to_be","c1","police"),("contact_via","c1","video_call"),("threatens","c1")},
        ("scam_type","c1","digital_arrest")),
 "Q3": ({("claims_to_be","c1","bank"),("contact_via","c1","sms")},
        ("scam_type","c1","refund_link")),
}
for name, (facts, goal) in Q.items():
    known, trace = forward_chain(facts, kb.RULES)
    ok, s, tree = backward_chain(goal, facts, kb.RULES)
    print(name, "FC derived:", goal in known, "| BC:", ok)
    for t in trace:
        print("  ", t["rule"], t["subst"], "->", t["derived"])
    print_tree(tree)
    print()