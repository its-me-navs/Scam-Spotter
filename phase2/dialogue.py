from . import kb
from .intent import recognise_intent
from .engine import forward_chain

ENTITY = getattr(kb, "ENTITY", "c1")   # remove once Person 1 pushes ENTITY

# advice action (from Person 1's contract) -> text shown to the user
ADVICE_TEXT = {
    "never_share_codes": "Never share your OTP, PIN or password with anyone.",
    "block_and_ignore": "Block the sender and do not reply.",
    "report_1930": "Call the cybercrime helpline 1930 as soon as possible.",
    "report_portal": "Report it at cybercrime.gov.in.",
    "inform_bank": "Inform your bank immediately.",
}


def _fmt(fact):                       # ("asks_for","c1","otp") -> "asks_for(c1, otp)"
    return f"{fact[0]}({', '.join(fact[1:])})"


class Dialogue:
    def __init__(self):
        self.facts = set(kb.FACTS)    # known true
        self.denied = set()           # user said no
        self.asked = set()            # questions already asked
        self.pending = None           # fact we are waiting for a yes/no on
        self.last_trace = []
        self.last_all = set()

    # ---- helpers ----------------------------------------------------------
    def _steps(self):
        return [{"rule": e["rule"],
                 "text": " AND ".join(_fmt(f) for f in e["used"]) + " => " + _fmt(e["derived"]),
                 "derived": list(e["derived"])} for e in self.last_trace]

    def _result(self, reply):
        return {"reply": reply, "steps": self._steps()}

    def _next_question(self):
        for pattern, question in kb.QUESTIONS.items():
            fact = tuple(ENTITY if p == "?x" else p for p in pattern)
            if fact in self.facts or fact in self.denied or fact in self.asked:
                continue
            self.asked.add(fact)
            self.pending = fact
            return question
        return None

    def _scam_reply(self):
        types = sorted(f[2] for f in self.last_all if f[0] == "scam_type" and f[1] == ENTITY)
        actions = sorted(f[2] for f in self.last_all if f[0] == "advice" and f[1] == ENTITY)
        head = "This looks like a scam"
        if types:
            head += " (" + ", ".join(t.replace("_", " ") for t in types) + ")"
        lines = [head + "."]
        lines += [ADVICE_TEXT.get(a, a.replace("_", " ")) for a in actions]
        lines.append("Type 'why' to see the rules I used.")
        return "\n".join(lines)

    # ---- main entry -------------------------------------------------------
    def handle(self, text):
        intent, new_facts = recognise_intent(text)

        if intent in ("yes", "no"):
            if self.pending is None:
                return self._result("I wasn't asking anything. Tell me what happened.")
            (self.facts if intent == "yes" else self.denied).add(self.pending)
            self.pending = None
        elif intent == "why":
            return self._result(self.why())
        elif intent == "greeting":
            return self._result("Hi! I help you check if a payment message, call or link is a scam. Tell me what happened.")
        elif intent == "unknown":
            return self._result("I only help with payment scams. Tell me what happened.")

        self.facts.update(new_facts)
        self.last_all, self.last_trace = forward_chain(self.facts, kb.RULES)

        if ("scam", ENTITY) in self.last_all:
            return self._result(self._scam_reply())
        question = self._next_question()
        if question:
            return self._result(question)
        return self._result("I can't confirm this is a scam from what you've told me, "
                            "but never share your OTP or PIN.")

    def why(self):
        if not self.last_trace:
            return "I haven't used any rules yet."
        lines = [f"{e['rule']}: " + " AND ".join(_fmt(f) for f in e["used"]) + " => " + _fmt(e["derived"])
                 for e in self.last_trace]
        return "Rules used:\n" + "\n".join(lines)