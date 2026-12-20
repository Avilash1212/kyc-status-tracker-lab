"""Pull Play Store reviews (newest first) for KYC-heavy Indian investing apps, back to a cutoff date."""
import sys, time, datetime as dt, pandas as pd
from google_play_scraper import reviews, Sort

APPS = {"Groww": "com.nextbillion.groww", "Angel One": "com.msf.angelmobile",
        "Upstox": "in.upstox.app", "Paytm Money": "com.paytmmoney"}
CUTOFF = dt.datetime(2025, 12, 20)
CAP = int(sys.argv[1]) if len(sys.argv) > 1 else 60000

rows = []
for name, pkg in APPS.items():
    token, got = None, 0
    while got < CAP:
        try:
            batch, token = reviews(pkg, lang="en", country="in", sort=Sort.NEWEST,
                                   count=200, continuation_token=token)
        except Exception as e:
            print(name, "error", e); time.sleep(2); continue
        if not batch: break
        for r in batch:
            rows.append({"app": name, "review_id": r["reviewId"], "date": r["at"],
                         "rating": r["score"], "text": r["content"],
                         "thumbs_up": r["thumbsUpCount"], "app_version": r.get("reviewCreatedVersion")})
        got += len(batch)
        if batch[-1]["at"] < CUTOFF or token is None: break
    print(name, got, "oldest", rows[-1]["date"], flush=True)

df = pd.DataFrame(rows).drop_duplicates("review_id")
df = df[df.date >= CUTOFF]
df.to_csv("/home/claude/kyc/data/reviews_raw.csv", index=False)
print(df.groupby("app").size())
