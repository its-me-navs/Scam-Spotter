"""Run the SAME 10 queries as Phase 1 (eval/ten_queries.py) through the rule-based agent.
Run from repo root:  python -m phase2.run_ten_queries
"""
import sys
import time

from app.guardrails import redact_detailed
from .dialogue import Dialogue

sys.stdout.reconfigure(encoding="utf-8")   # so the rupee sign prints on Windows

QUERIES = [
    "What is the cybercrime helpline number in India?",
    "Where can I report an online payment fraud?",
    "A caller says he is from my bank and needs my OTP to stop a fraud. Is this a scam?",
    "A buyer asked me to scan his QR code and enter my PIN to receive payment. Is that safe?",
    "I already sent money to a scammer. What should I do first?",
    "My friend, whom I know well, asked to borrow ₹2000. Is this a scam?",
    "Someone phoned pretending to be from the bank and asked for the code that came on my phone",
    "A person on a call asked me to read out the 6-digit number I just received",
    "What is the capital of France?",
    "Is this a scam?",
]

times = []
for i, q in enumerate(QUERIES, 1):
    clean, _ = redact_detailed(q)
    d = Dialogue()                          # fresh memory for every query
    t = time.perf_counter()
    out = d.handle(clean)
    dt = time.perf_counter() - t
    times.append(dt)
    rules = [s["rule"] for s in out["steps"]]
    scam = ("scam", "c1") in d.last_all
    print(f"\n#{i} {q}\n  scam_derived={scam} rules_fired={rules} time={dt * 1000:.2f} ms\n  {out['reply']}")

print(f"\nAverage response time: {sum(times) / len(times) * 1000:.2f} ms")
