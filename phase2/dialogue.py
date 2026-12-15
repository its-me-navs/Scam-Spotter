class Dialogue:
    def handle(self, text):
        return {"reply": "echo: " + text, "steps": []}
    def why(self):
        return "no rules fired yet"