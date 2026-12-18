"""Intent recognition + fact extraction. Regex/keywords only: offline, no AI."""
import re

try:
    from .kb import ENTITY as E
except ImportError:      # temporary until Person 1 pushes kb.py
    E = "c1"

# --- building blocks -------------------------------------------------------
ASK = r"(?:ask|want|need|demand|insist|request|told|tell|share|give|send|sent|read|provide|enter)\w*"
CLAIM = r"(?:from|claim\w*|pretend\w*|posing|impersonat\w*|saying|said|says)"
FAM = r"(?:son|daughter|brother|sister|father|mother|dad|mom|mum|uncle|aunt|cousin|nephew|relative|friend)"


def asks(item):       # "<asking verb> ... <item>" within 30 characters
    return rf"\b{ASK}\b.{{0,30}}?{item}"


def claims(party):    # "<from/claims/said> ... <party>" within 30 characters
    return rf"\b{CLAIM}\b.{{0,30}}?\b(?:{party})\b"


# --- (regex, fact) table: one row per fact ---------------------------------
RAW = [
    # asks_for(?x, item)
    (asks(r"(?:\botp\b|one[- ]time password|verification (?:code|number)|security code|\[code\]|(?<!qr )\bcode\b)"), ("asks_for", E, "otp")),
    (asks(r"(?:\bupi ?pin\b|\bm?pin\b)"), ("asks_for", E, "pin")),
    (asks(r"(?<!time )(?<!time-)\bpassword\b"), ("asks_for", E, "password")),
    (asks(r"(?:card (?:number|details|no)\b|\bcvv\b|\[card\])"), ("asks_for", E, "card_number")),
    (r"\b(?:any ?desk|team ?viewer|quick ?support|screen[- ]?shar\w*|remote (?:access|control)|share (?:my |your |the )?screen)\b", ("asks_for", E, "screen_share")),
    # claims_to_be(?x, party)
    (claims(r"bank(?!\s+(?:account|acc)\b)"), ("claims_to_be", E, "bank")),
    (claims(r"police|cyber ?cell|inspector|crime branch"), ("claims_to_be", E, "police")),
    (claims(r"cbi|customs|narcotics|enforcement directorate"), ("claims_to_be", E, "cbi")),
    (claims(r"courier|parcel"), ("claims_to_be", E, "courier")),
    (claims(r"customer (?:care|support|service)|tech(?:nical)? support|help ?desk|support (?:agent|executive|team)"), ("claims_to_be", E, "support")),
    (rf"\b(?:sounds? like|voice of|claims? to be|pretend\w*|says? (?:it is|it's|he is|he's|she is|she's|that (?:he|she) is)|saying (?:he|she|it) is)\b.{{0,20}}\b{FAM}\b|\b(?:call|message|msg) from (?:a |my )?{FAM}\b", ("claims_to_be", E, "family")),
    (r"\bbuyer\b|\bwants? to buy\b|\binterested in buying\b|\bbuying my\b", ("claims_to_be", E, "buyer")),
    (r"\b(?:recruiter|hr (?:manager|team|executive)|job offer|offer letter|work[- ]from[- ]home|part[- ]time job|online job|task[- ]based)\b", ("claims_to_be", E, "employer")),
    # contact_via(?x, channel)
    (r"\bcaller\b|\b(?:called|calling|phoned|rang)\s+(?:me|us|my|saying|and|claiming|from)\b|\b(?:got|received|had|get)\s+(?:a |an |another )?(?:phone )?call\b|\bphone call\b", ("contact_via", E, "call")),
    (r"\b(?:sms|text message|whatsapp|whats ?app|msg)\b|\b(?:got|received|get|had)\s+(?:a |an |another )?(?:text|message)\b|\bmessage from\b", ("contact_via", E, "sms")),
    (r"\bvideo ?call\b|\bvideo ?chat\b", ("contact_via", E, "video_call")),
    (r"(?:https?://|www\.)\S+|\b(?:link|url)\b", ("contact_via", E, "link")),
    (r"\bqr\b|\bscan\w*\s+(?:the |a |this )?code\b", ("contact_via", E, "qr")),
    # requests_payment(?x, purpose)
    (r"\b(?:fee|fees|charges?|duty|tax|clearance)\b.{0,30}\b(?:pay|send|transfer|deposit)\w*|\b(?:pay|send|transfer|deposit)\w*\b.{0,30}\b(?:fee|fees|charges?|duty|tax|clearance)\b", ("requests_payment", E, "fee")),
    (r"(?<!\w)(?:one rupee|1 rupee|rs\.? ?1|re\.? ?1|₹ ?1)(?!\d)|\bverification (?:amount|payment)\b", ("requests_payment", E, "verification")),
    (r"\b(?:invest\w*|deposit\w*|returns?|profit|double (?:my|your|the) money)\b", ("requests_payment", E, "deposit")),
    (r"\b(?:accident|hospital|emergency|bail|surgery)\b.{0,60}\b(?:money|pay|send|transfer|rupees|rs|urgent\w*)\b|\b(?:money|pay|send|transfer)\b.{0,60}\b(?:accident|hospital|emergency|bail|surgery)\b", ("requests_payment", E, "emergency")),
    # one-argument facts
    (r"\b(?:urgent\w*|immediately|right now|asap|at once|hurry|quickly|within (?:an |\d+ )?(?:hours?|minutes?|mins?))\b", ("urgent", E)),
    (r"\b(?:threat\w*|arrest\w*|jail|warrant|legal action|fir|seiz\w*|court|will be (?:blocked|suspended|closed|frozen|deactivated))\b", ("threatens", E)),
    (r"\b(?:i|you|we) (?:have |'ve )?won\b|\bwinner\b|\blottery\b|\bprize\b|\blucky draw\b|\bcashback\b|\bjackpot\b|\breward\w*|\bgift\b", ("offers_reward", E)),
    (r"(?:https?://|www\.)\S+|\b(?:link|url)\b", ("sent_link", E)),
    (r"\b(?:unknown|new|strange|random|unfamiliar|different|unsaved|foreign)\s+(?:number|person|caller|sender|contact|id|account)\b|\bstranger\b|\bsomeone (?:i|we) (?:don't|do not|dont) know\b", ("unknown_sender", E)),
    (r"\b(?:lost|deducted|debited|withdrawn|stolen|missing|gone)\b.{0,30}\b(?:money|amount|rs|rupees?)\b|\b(?:money|amount|rupees?|rs\.?)\b.{0,30}\b(?:deducted|debited|withdrawn|stolen|missing|gone|lost)\b|\b(?:deducted|debited)\b|\bunauthori[sz]ed\b", ("money_lost", E)),
    (r"\bkyc\b|\bknow your customer\b", ("mentions_kyc", E)),
    (r"\b(?:clicked|tapped|opened|visited)\b.{0,25}\b(?:link|url)\b|\b(?:link|url)\b.{0,25}\b(?:i clicked|i opened|i tapped)\b", ("clicked", E)),
]
PATTERNS = [(re.compile(rx), fact) for rx, fact in RAW]

NEG = re.compile(r"\b(?:not|never|without|didnt|dont|doesnt|wasnt|isnt|cant)\b|n't")
CLAUSE_BREAK = re.compile(r"[,.;!?]| but | and ")

YES = {"yes", "y", "yeah", "yep", "yup", "haan", "ha", "sure", "correct", "right",
       "he did", "she did", "they did", "i did", "it did", "yes he did", "yes she did"}
NO = {"no", "n", "nope", "nah", "nahi", "not really", "he didnt", "she didnt",
      "they didnt", "i didnt", "it didnt", "didnt", "did not", "no he didnt", "no she didnt"}
GREETING = re.compile(r"^(?:hi+|hello|hey|namaste|good (?:morning|afternoon|evening))\b")
WHY = re.compile(r"^(?:why\b.{0,25}|how come\b.{0,20}|explain\b.{0,15}|how do you know\b.{0,15}|show (?:me )?(?:the )?(?:rules|reasoning)\b.{0,10})$")
ASK_SCAM = re.compile(r"\b(?:is (?:this|it|that)(?: a)? (?:scam|fraud|fake|real|genuine|legit)|scam|fraud|genuine|legit)\b")
WHAT_TO_DO = re.compile(r"\bwhat (?:should|do|can|now)\b.{0,10}\b(?:do|i)\b|\bwhat now\b|\bhow (?:do|can) i (?:report|recover|get)\b|\breport\b|\bcomplaint\b|\bhelpline\b|\b1930\b")


def _negated(t, start):
    window = CLAUSE_BREAK.split(t[max(0, start - 25):start])[-1]
    return bool(NEG.search(window))


def extract_facts(t):
    facts = []
    for rx, fact in PATTERNS:
        for m in rx.finditer(t):
            if not _negated(t, m.start()):
                if fact not in facts:
                    facts.append(fact)
                break
    return facts


def recognise_intent(text):
    """Return (intent, facts). intent: yes/no/why/report_scam/ask_scam/what_to_do/greeting/unknown."""
    t = text.lower().replace("\u2019", "'").strip()
    plain = re.sub(r"[^a-z0-9 ]", "", t)          # "No." / "didn't" -> "no" / "didnt"
    plain = re.sub(r"\s+", " ", plain).strip()
    if plain in YES:                               # whole message only, so
        return "yes", []                           # "no, he asked my OTP" is NOT a plain "no"
    if plain in NO:
        return "no", []
    if WHY.match(plain):
        return "why", []
    facts = extract_facts(t)
    if WHAT_TO_DO.search(t):
        return "what_to_do", facts
    if ASK_SCAM.search(t):
        return "ask_scam", facts
    if facts:
        return "report_scam", facts
    if GREETING.match(plain):
        return "greeting", []
    return "unknown", []


if __name__ == "__main__":
    tests = [
        "caller from the bank asked my OTP urgently",
        "he wanted my verification number",
        "he didn't ask for my OTP",
        "no, he asked for my OTP",
        "yes", "No.", "why?", "what is the weather today",
        "got a message with a link saying my KYC will be blocked",
        "he asked me to send Rs 1 to verify",
        "buyer asked me to scan a QR code to receive money",
        "someone who sounds like my son called saying he had an accident and needs money urgently",
        "caller said he is from CBI and I will be arrested, install anydesk",
        "money was deducted from my bank account",
        "what should I do now",
        "hello",
        "i clicked the link",
        "he said my kyc expired",
    ]
    for s in tests:
        print(s, "->", recognise_intent(s))