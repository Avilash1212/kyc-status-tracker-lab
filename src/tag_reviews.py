"""Filter reviews about KYC / onboarding and tag them by funnel step and cause (rule-based, multi-label)."""
import re, pandas as pd
df = pd.read_csv("data/reviews_raw.csv")
t = df.text.fillna("").str.lower()

ONBOARD = r"\b(kyc|e-?kyc|account opening|open(ing)? (an |my |the |demat )?(demat )?account|sign ?up|signing up|register|registration|onboard\w*|e-?sign|selfie|ipv|in.person verification|digilocker|aadha?a?r|adhar|penny ?drop|document verification|documents? (are )?(pending|rejected|verification)|liveness|account (is |not |still )?(not )?(yet )?(opened|activated|approved))\b"
EXISTING = r"\b(re-?kyc|kyc update|update (my )?kyc|kyc (is )?(on )?hold|reactivat\w*|mutual fund kyc|ckyc|modif\w+ kyc|minor account|close (my )?account|closure|deactivat\w*)\b"
NOISE = r"\b(amc|referr?al|refer\w*|brokerage|withdraw\w*|charges?)\b"

STEPS = {  # funnel step -> pattern
 "1_otp_login":   r"\b(otp|mobile number|phone number|email verification|login)\b",
 "2_pan":         r"\b(pan|pan ?card|pan number|name mismatch|father'?s name)\b",
 "3_aadhaar_id":  r"\b(aadha?a?r|adhar|digilocker|address proof|id proof|birth proof)\b",
 "4_selfie_ipv":  r"\b(selfie|ipv|in.person|video (kyc|verification|call)|face|liveness|photo|camera|webcam)\b",
 "5_bank":        r"\b(bank (account|details|verification)|penny|1 ?(rs|rupee|re)\b|ifsc|cheque|upi mandate)\b",
 "6_esign":       r"\b(e-?sign|signature|sign the|nsdl|cdsl|otp for esign)\b",
 "7_review_wait": r"(\b(pending|under (review|process|verification)|in process|waiting|not (yet )?(approved|activated|opened|verified)|verification failed|still (showing|not|in)|hafte|din se)\b|\d+\s*(hours?|hrs?|days?|weeks?|months?)\b)",
}
CAUSES = {
 "app_bug_stuck": r"\b(stuck|loading|buffering|error|not working|crash\w*|again and again|loop|failed|glitch|freez\w*)\b",
 "slow_approval": r"\b(pending|days|weeks?|months?|waiting|still (not|showing)|delay\w*|slow)\b",
 "rejection":     r"\b(rejected|rejection|mismatch|failed|invalid)\b",
 "support_gap":   r"\b(customer (care|support|service)|support team|no response|no reply|call back|ticket|chat ?bot|bots?)\b",
 "camera_light":  r"\b(camera|blur\w*|light\w*|dark|photo (not|quality)|face (not|mismatch))\b",
 "language":      r"\b(hindi|english|language|samajh)\b",
 "cant_edit":     r"\b(can'?t (change|edit|undo|correct)|not able to (change|edit|correct|undo)|wrong (pan|name|details))\b",
}
d = df.copy()
d["onboarding"] = t.str.contains(ONBOARD) & ~(t.str.contains(NOISE) & ~t.str.contains(r"\bkyc\b"))
d["existing_user"] = t.str.contains(EXISTING)
k = d[d.onboarding & ~d.existing_user & (d.rating <= 3)].copy()   # complaints only
tk = k.text.str.lower()
for c, p in {**STEPS, **CAUSES}.items(): k[c] = tk.str.contains(p).astype(int)
k["any_step"] = k[list(STEPS)].sum(axis=1) > 0
k["unspecified"] = (~k.any_step).astype(int)
k.to_csv("data/reviews_kyc_tagged.csv", index=False)
d[d.onboarding & d.existing_user].to_csv("data/reviews_existing_user_kyc.csv", index=False)
print("total reviews", len(df), "| new-user onboarding", len(k), "| existing-user KYC", int((d.onboarding & d.existing_user).sum()))
