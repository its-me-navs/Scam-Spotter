import re
from .kb import ENTITY          # "c1"

FACT_PATTERNS = [               # (regex, fact tuple). You fill these in.
    # (r"(ask|want|share|send|give).{0,25}\botp\b", ("asks_for", ENTITY, "otp")),
]

def recognise_intent(text):
    t = text.lower().strip()
    # 1. short yes/no/why messages first -> ("yes", []), ("no", []), ("why", [])
    # 2. run every FACT_PATTERNS regex, skipping a match that follows "not/didn't/never"
    # 3. facts found -> "report_scam"; "is this a scam" -> "ask_scam"; "what should I do" -> "what_to_do"
    # 4. greeting / unknown otherwise
    return intent, facts