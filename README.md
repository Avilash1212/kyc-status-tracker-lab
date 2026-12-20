# KYC Status Tracker: experiment lab

**Problem:** New investors on Indian broking apps finish KYC, then wait days at "under verification" with no idea when it will end, so they call support or give up.
**User:** Priya, 24, a first-time investor in a Tier-2 city, waiting for her demat account to be activated.

![Experiment](docs/screenshots/2_experiment.png)

## What it does
- **Evidence:** 12 months of public Play Store reviews (about 98,000) from Groww, Angel One, Upstox and Paytm Money, filtered to onboarding complaints and **hand-labelled by funnel step** (156 reviews).
- **Experiment:** a simulated 3-arm A/B test: the current "24–48 hours" message vs an honest static message vs a status tracker with a personalised date.
- **Decision:** pre-registered ship rules, a decision memo and a one-page PRD.

## Key findings
| | Result |
|---|---|
| Largest complaint group | **34%** are about the wait *after* submitting KYC (waiting for approval, or the app re-asking for KYC) |
| Tracker vs current | **−46%** support contacts per 100 waiting users (95% CI −51% to −41%) |
| Tracker vs honest message | **−32%** (95% CI −38% to −24%) |
| Honest message vs current | about **−18% on average**: borderline against the 18% bar |
| Date accuracy (guardrail ≥ 90%) | 92.9% |

**Decision:** ship the honest message now (a free copy change). Build the tracker, which clears both pre-registered bars in every repeated run.
**Why the tracker wins:** to be right for 90% of users, one message for everyone must say "8 days". A personalised date can tell 58% of users "5 days or less" and still be right 93% of the time.

## Data
- **Reviews:** public Google Play reviews, collected with `src/scrape_reviews.py`. The raw file is not committed; run the script to rebuild it.
- **Experiment:** fully **synthetic**. No real user or company data was used.

## Assumptions (all invented, all in `config.yaml`)
2,000 KYC submissions a day · approval time lognormal (median 2 days, about 18% over 5 days, about 5% over 10) · 5% daily chance a waiting user contacts support, doubling once past the promised time · 1.5% daily abandonment · tracker cuts contacts by 25% before the date and **raises them 50% once the date is missed** · tracker cuts abandonment by 10%.

## Where it fails / limits
1. **The effect sizes come from assumed behaviour.** I stand behind the direction and the mechanism (personalised beats generic), not the exact percentages.
2. **The honest message's pass/fail is luck.** It lands between about −16% and −21% from run to run, right on the 18% bar.
3. **Reviews over-represent users who waited.** Users who quit early rarely review, so the "34%" overstates the wait relative to early drop-off.
4. **Date padding matters.** At the 85th percentile, the 90% accuracy guardrail fails in 87% of runs.

## Decisions I made
| Decision | What it cost |
|---|---|
| Targeted the post-submission wait (largest complaint) over the selfie step | A UI change can't shorten an ops wait, so the metric is support contacts, not completion |
| Added an honest-message arm | About 50% more users, but it separates "being honest" from "building a tracker" |
| A single date, not a range | Clearer, but it has to be padded to the 90th percentile, so it looks later than the typical wait |
| 18% bar to ship; 15% extra to justify the tracker over the honest message | A higher bar fits the engineering cost and halves the test length versus 10% |
| Manual labelling over keyword rules | Slower, but the keyword rules misclassified about a quarter of reviews |

## Not in scope
Making approval faster (an ops change; recommended separately), real user data, a chatbot, rejection fix-it flows (v2).

## Docs
- [PM brief](docs/pm_brief.md) · [Decision memo](docs/decision_memo.md) · [PRD](docs/prd_kyc_status_tracker.md)

## Run it
```bash
pip install -r requirements.txt
pytest -q
streamlit run app/streamlit_app.py
```

*This is a teaching project. Results are simulated and do not describe any real company's KYC process.*
