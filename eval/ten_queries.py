import time
from app.llm import get_llm
from app.pipeline import ScamSpotter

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

llm = get_llm()
print("LLM:", llm.name)            # must NOT say 'mock'
bot = ScamSpotter(llm=llm)
times = []
for i, q in enumerate(QUERIES, 1):
    t = time.perf_counter()
    r = bot.ask(q, "llm")
    dt = time.perf_counter() - t
    times.append(dt)
    print(f"\n#{i} {q}\n  status={r.status} category={r.category_id} time={dt:.2f}s "
          f"model_failed={'model call failed' in r.guardrail_events}\n  {r.text}")
print(f"\nAverage response time: {sum(times)/len(times):.2f} s")