# FACTS: what is known about the user's situation, as tuples.
FACTS = []

# RULES: at least 15. Format (from the assignment): scam(x) <- asks_for_otp(x) AND claims_bank(x)
# {"id": "R1", "head": ("scam", "?x"), "body": [("asks_for_otp", "?x"), ("claims_bank", "?x")]}
RULES = []

# Questions to ask when a needed fact is missing: predicate -> question
QUESTIONS = {}