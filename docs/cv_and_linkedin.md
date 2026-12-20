# CV line
**KYC Status Tracker experiment (fintech PM project):** Hand-labelled 156 Play Store complaints across four Indian broking apps to identify post-KYC waiting as the top pain (34%). Designed and ran a simulated 3-arm A/B test with pre-registered ship rules and guardrails. A personalised approval-date tracker cut support contacts by 46% (32% beyond a static message). Wrote the decision memo and PRD.

# LinkedIn post (draft)
The biggest complaint in KYC onboarding isn't the selfie. It's the waiting.

I read 156 low-rated onboarding reviews from Groww, Angel One, Upstox and Paytm Money. A third were about what happens *after* you submit: days at "under verification", no updates, no one to call.

A UI change can't make ops faster. So I asked a different question: can we make the wait cost less?

I ran a simulated 3-arm experiment:
→ Current "24–48 hours" message
→ An honest "usually within 8 days" message
→ A tracker with a personalised date

What I learned:
1. Honesty helps, but a one-size message has to say "8 days" to be right for most people.
2. A personalised date can tell most users "5 days or less" and still be right 93% of the time.
3. A missed date is worse than no date, so the guardrail on date accuracy mattered more than the headline metric.

Decision: ship the honest message now (it's free), build the tracker.

Full write-up, PRD and an interactive app: [GitHub link]
(Results are simulated; the assumptions are in the repo.)
