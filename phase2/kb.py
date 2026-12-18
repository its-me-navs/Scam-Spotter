ENTITY = "c1"
# FACTS: what is known about the user's situation, as tuples.
FACTS = set()

# RULES: at least 15. Format (from the assignment): scam(x) <- asks_for_otp(x) AND claims_bank(x)
# {"id": "R1", "head": ("scam", "?x"), "body": [("asks_for_otp", "?x"), ("claims_bank", "?x")]}
RULES = [
  {"id":"R0","head":("scam","?x"),
  "body":[("scam_type","?x","?t")]},
 {"id":"R1","head":("scam_type","?x","otp_theft"),
  "body":[("asks_for","?x","otp"),("claims_to_be","?x","bank")]},
 {"id":"R2","head":("scam_type","?x","otp_theft"),
  "body":[("asks_for","?x","otp"),("unknown_sender","?x")]},
 {"id":"R3","head":("scam_type","?x","fake_kyc"),
  "body":[("claims_to_be","?x","bank"),("mentions_kyc","?x"),("sent_link","?x")]},
  
 {"id":"R4","head":("scam_type","?x","refund_link"),
  "body":[("sent_link","?x"),("offers_reward","?x")]},
 {"id":"R5","head":("scam_type","?x","qr_trick"),
  "body":[("contact_via","?x","qr"),("claims_to_be","?x","buyer")]},
 {"id":"R6","head":("scam_type","?x","digital_arrest"),
  "body":[("claims_to_be","?x","police"),("contact_via","?x","video_call"),("threatens","?x")]},

 {"id":"R7","head":("scam_type","?x","digital_arrest"),
  "body":[("claims_to_be","?x","cbi"),("threatens","?x")]},
 {"id":"R8","head":("scam_type","?x","clicked_link"),
  "body":[("sent_link","?x"),("clicked","?x")]},
]

QUESTIONS = {
 ("asks_for","?x","otp"):        "Did the caller ask for your OTP?",
 ("claims_to_be","?x","bank"):   "Did they say they are from your bank?",
 ("claims_to_be","?x","police"): "Did they say they are police?",
 ("claims_to_be","?x","cbi"):    "Did they say they are from the CBI?",
 ("claims_to_be","?x","buyer"):  "Is the person claiming to be a buyer?",
 ("contact_via","?x","video_call"): "Was this over a video call?",
 ("contact_via","?x","qr"):      "Were you asked to scan a QR code?",
 ("threatens","?x"):             "Did they threaten you with arrest or legal action?",
 ("unknown_sender","?x"):        "Is the sender someone you don't know?",
 ("mentions_kyc","?x"):          "Did the message mention KYC or account verification?",
 ("sent_link","?x"):             "Did they send you a link?",
 ("offers_reward","?x"):         "Were you offered a refund, prize or reward?",
 ("clicked","?x"):               "Did you click the link?",
}