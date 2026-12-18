# Rules R9-R15 (Person 2)

For each rule: plain English, then the tuple rule, then how each body fact gets into the engine
(intent.py detects it, or QUESTIONS asks it).

## R9 family_emergency
English:
Tuple:
Body facts detected by: English: If the caller claims to be a family member and asks for emergency money, it is a family emergency scam.
Tuple: {"id": "R9", "head": ("scam_type", "?x", "family_emergency"), "body": [("claims_to_be", "?x", "family"), ("requests_payment", "?x", "emergency")]}
Body facts detected by: claims_to_be(family) -> intent.py + QUESTIONS; requests_payment(emergency) -> intent.py + QUESTIONS

## R10 lottery_prize
English:
Tuple:
Body facts detected by: 

## R11 job_investment
English:
Tuple:
Body facts detected by: 

## R12 send_one_rupee
English:
Tuple:
Body facts detected by: 

## R13 unauthorised_debit
English:
Tuple:
Body facts detected by: 

## R14 fake_support
English:
Tuple:
Body facts detected by: 

## R15 advice rule
English:
Tuple:
Body facts detected by: 
