## Interface contract (Person 1, engine and logic)

### 1. Predicates (draft, arity in brackets)
One entity per conversation: kb.ENTITY = "c1" (the call, message or link in question). ?x ranges over it.
- asks_for(?x, item)        item: otp, pin, password, card_number, screen_share
- claims_to_be(?x, party)   party: bank, police, cbi, courier, support, family, buyer, employer
- contact_via(?x, channel)  channel: call, sms, video_call, link, qr
- requests_payment(?x, purpose)  purpose: fee, verification, deposit, emergency
- urgent(?x), threatens(?x), offers_reward(?x), sent_link(?x), unknown_sender(?x), money_lost(?x)   [arity 1]
Conclusions: scam(?x), scam_type(?x, type), advice(?x, action)
  type: otp_theft, fake_kyc, refund_link, qr_trick, digital_arrest, ...
  action: never_share_codes, block_and_ignore, report_1930, report_portal, inform_bank, ...

### 2. Goal format
Query: ("scam", "?x"), ("scam_type", "c1", "?t"), ("advice", "c1", "?a").
Constants are lowercase strings; variables start with "?".

### 3. Signatures
unify(x, y, subst) -> dict | None
substitute(term, subst) -> term
forward_chain(facts, rules) -> (all_facts: set of tuples, trace: list)
backward_chain(goal, facts, rules, subst=None) -> (ok: bool, subst: dict, proof: dict)
facts = set/list of tuples; rules = list of {"id","head","body"}.

### 4. Trace entry (forward_chain)
{"rule": "R1", "subst": {"?x": "c1"}, "used": [fact, ...], "derived": fact}
Proof tree node (backward_chain):
{"goal": term, "rule": "R1" or "fact", "subst": {...}, "children": [node, ...]}

### 5. QUESTIONS (kb.py)
key = fact pattern tuple with ?x, value = question string, e.g.
("asks_for", "?x", "otp"): "Did the caller ask for your OTP?"
Askable facts = the keys of QUESTIONS. Dialogue replaces ?x with kb.ENTITY, asks if the fact is
unknown and unasked, adds it on "yes", and remembers the "no". Missing facts count as false.

### 6. Names in kb.py
kb.ENTITY, kb.FACTS (starting facts, usually empty), kb.RULES, kb.QUESTIONS.

### 7. Rule split (by scam category)
Person 1 (R1-R8): otp_theft, fake_kyc, refund_link, qr_trick, digital_arrest, clicked_link.
Person 2 (R9-R15+): family_emergency, lottery_prize, job_investment, send_one_rupee,
unauthorised_debit, fake_support, plus advice and reporting rules.

### 8. Report Queries
| # | Query (plain English) | Facts | Goal | Expected |
|---|-----------------------|-------|------|----------|
| Q1 | Caller claims to be bank, asks OTP | asks_for(c1,otp), claims_to_be(c1,bank), contact_via(c1,call) | scam_type(c1,otp_theft) | YES |
| Q2 | Video call, "police", threatens arrest | claims_to_be(c1,police), contact_via(c1,video_call), threatens(c1) | scam_type(c1,digital_arrest) | YES |
| Q3 | Bank SMS about refund, no link | claims_to_be(c1,bank), contact_via(c1,sms) | scam_type(c1,refund_link) | NO |