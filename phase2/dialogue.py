from . import kb
from .intent import recognise_intent
from .engine import forward_chain

ENTITY = getattr(kb, "ENTITY", "c1")   # remove once Person 1 pushes ENTITY


class Dialogue:
    def __init__(self):
        self.facts = set(kb.FACTS)
        self.denied = set()
        self.asked = set()
        self.pending = None
        self.last_trace = []
        self.last_all = set()

    def handle(self, text):
        intent, new_facts = recognise_intent(text)
        # TODO: your handle() blocks go here (steps 5.2 to 5.9)
        return {"reply": "intent: " + intent, "steps": []}

    def why(self):
        return "I haven't used any rules yet."