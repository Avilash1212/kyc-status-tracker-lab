# Experiment readout and decision memo: KYC status tracker

**Author:** Avilash Hazra · **Date:** 20 Dec 2026 · **Status:** decision made
**Important:** all results come from a simulation. The assumptions are in `config.yaml`. No real user data was used.

## 1. Problem
I read 156 low-rated Play Store reviews about onboarding, from Groww, Angel One, Upstox and Paytm Money over the last 12 months. About a third are about the wait after users submit KYC: days at "under verification" with no idea what is happening, or KYC done and the app asking for it again. About 1 in 5 also say they could not reach support.

The wait itself is an operations problem that a UI change cannot shorten. So this experiment targets **the cost of waiting**: support contacts and abandonment.

## 2. Hypothesis
Showing waiting users an accurate, personalised completion date with stage updates reduces support contacts, without increasing abandonment or approval time.

## 3. Design: 3-arm test
| Arm | What the user sees |
|---|---|
| A: Current | "KYC will be done in 24–48 hours" (the typical wait is 2–3 days, so many users go past it) |
| B: Honest message | "Usually done within 8 days". 8 days is the point by which 90% of all users are approved, the same accuracy bar as C |
| C: Tracker | Stages (Submitted → Documents checked → e-Sign → Exchange activation → Active) plus a personalised date set at the 90th percentile of each user's predicted wait, plus updates |

The honest-message arm separates **how much of the gain comes from being honest about the wait** from **how much the tracker itself adds**.

- **Primary metric:** support contacts per 100 waiting users.
- **Guardrails:** abandonment before activation, time to activation, date accuracy (at least 90%).
- **Sample size:** 8,673 users per arm, to detect an extra 15% drop for the tracker over the honest message (power 80%). There are two comparisons, so each uses α = 0.025 (Bonferroni).
- **Duration:** 14 days of enrolment at 2,000 sign-ups a day, plus 30 days of follow-up. The follow-up window, not the sample size, sets the test length.
- **Pipeline check:** an A/A test gave 6.5% false positives over 200 runs, against 5% expected.

## 4. Pre-registered decision rules (written before results)
1. **Tracker vs current:** ship if contacts fall by at least 18%, the 95% CI excludes 0, abandonment does not rise and date accuracy is at least 90%. *Why 18%: [Avilash to confirm] the smallest drop where the saving in support agent time pays back the build and notification costs within about 6 months.*
2. **Build the tracker over the honest message** only if it cuts contacts by at least an extra **15%**. The tracker needs engineering, an estimation model and notifications, while the honest message is a one-line copy change, so the tracker must clearly earn its cost.

## 5. Results
| Comparison | Contacts per 100 | Change | 95% CI |
|---|---|---|---|
| B Honest vs A Current | 20.9 → 16.6 | −20.9% | −27.3% to −13.5% |
| C Tracker vs A Current | 20.9 → 11.3 | **−46.0%** | −50.6% to −40.6% |
| C Tracker vs B Honest | 16.6 → 11.3 | **−31.7%** | −37.9% to −24.2% |

- **Abandonment:** 3.8% (A), 4.0% (B), 3.3% (C). No guardrail breach for the tracker. The honest message's +0.2 points is within noise.
- **Time to activation:** no difference (average gap about 0.01 days).
- **Date accuracy:** B 91.5%, C 92.9%. Both clear 90%.
- **Repeatability:** across 30 repeated runs, the averages were −18% (honest vs current), −44% (tracker vs current) and −31% (tracker vs honest). The tracker results hold in every run. **The honest message sits right on the 18% bar: depending on the run it lands between about −16% and −21%.** This is the seed-2026 run shown in the app.

## 6. Decision
- **Tracker: SHIP.** It clears rule 1 (−46% vs an 18% bar) and rule 2 (−32% vs a 15% bar), in every repeated run.
- **Honest message: ship now as an interim fix.** Its effect (about −18% on average) is borderline against the 18% bar. That bar was set for a feature with engineering cost, though, and this is a one-line copy change with no harm, so it ships while the tracker is being built.

## 7. Why the tracker wins
To be right for 90% of users, a message that is the same for everyone has to say "8 days", even though most users are approved in 2–3. The tracker personalises the date: it tells 58% of users "within 5 days" or sooner and is still right 93% of the time.

**Stress test:** I removed the assumption that seeing the stages is itself reassuring. The tracker still beats the honest message by about 15%, from the personalised date alone. That is the most robust finding.

## 8. Limitations
- **The size of the effects comes from assumed behaviour.** The direction and the mechanism (personalised beats generic) are the claims I stand behind, not the exact percentages.
- **Reviews over-represent users who submitted and waited.** Users who quit early rarely write reviews.
- **The date model is assumed to be well calibrated.** If it is less accurate in practice, date accuracy could fall below 90%. Padding the date to the 85th percentile already fails the guardrail in 87% of runs.
- **Segments (city tier, language, device) were not modelled for this test.**

## 9. Risks and what I'd monitor after launch
- Weekly date accuracy, with an alert below 90%.
- Contact rate among users whose date was missed. In the model, missed dates cause 50% more contacts than the current app.
- Notification opt-outs.

## 10. Next steps
- **v2:** specific rejection reasons with a fix-it button.
- **v3:** an ops dashboard of stuck applications.
- **Ops recommendation:** the biggest complaint is the wait itself. Share the "stuck for more than 5 days" data with ops.
