# PRD: KYC Status Tracker (v1)

**Owner:** Avilash Hazra · **Status:** approved after the experiment · **Date:** 20 Dec 2026
**Related:** `pm_brief.md`, `decision_memo.md`

## 1. Problem
Users who have completed KYC wait days at "under verification" with no visibility into what is happening. The current "24–48 hours" promise is missed for many users, and they respond by contacting support or abandoning. About a third of low-rated onboarding reviews are about this wait.

## 2. Goals and non-goals
**Goals**
- Reduce support contacts from users waiting for approval. The experiment showed −42% against the current app and −31% against an honest static message.
- Give every waiting user a date they can trust: at least 90% of users approved by the date shown.

**Non-goals**
- Making approval faster. That is an ops initiative, recommended separately.
- Changing any KYC check.
- A support chatbot.

## 3. Users and stories
- **Priya, a first-time investor:** "I want to see where my application is and the date it will be done, so I don't need to call support."
- **Priya again:** "If my date slips, I want to hear it from the app before I have to ask."
- **Support lead:** "I want fewer 'where is my account?' tickets."
- **Ops lead:** "I want stage-level timestamps so I can see where applications get stuck."

## 4. Requirements (v1)
| # | Requirement | Priority |
|---|---|---|
| R1 | Tracker screen showing 5 stages: Submitted → Documents checked → e-Sign verified → Exchange activation → Active. Each stage shows *done*, *in progress* or *waiting*, with a timestamp once done. | Must |
| R2 | Personalised date ("Active by Tue, 23 Dec"), set at the **90th percentile** of the user's predicted wait and rounded up to a whole day. The date never moves earlier once shown. | Must |
| R3 | Push notification (SMS if push is off) when each stage completes. At most 1 per day, except the final "You're active" message. | Must |
| R4 | **Missed-date handling:** if the model predicts the date will be missed, notify the user *before* the date, give a new date and say why in plain language ("Exchange activation is taking longer than usual"). | Must |
| R5 | Tracker is the first screen after login until the account is active. | Must |
| R6 | Status syncs across app and web. Once KYC is complete, the app must not ask for KYC again (the "re-asks" problem seen in 6% of reviews). | Must |
| R7 | Help link on the tracker that opens a pre-filled ticket with the stage and application ID. | Should |
| R7b | If documents are rejected, show a clear "There's a problem with your documents" state with a support link (the full fix-it flow comes in v2). | Must |
| R8 | Specific rejection reason with a fix-it button ("Your PAN name doesn't match Aadhaar. Fix it here"). | v2 |

## 5. Date model (v1)
- **Inputs:** stage timestamps, document type (DigiLocker vs uploaded), day of the week and holidays, current queue length per stage.
- **Output:** a predicted wait distribution per user. The app shows its 90th percentile.
- **Fallback:** if the model is unavailable, show the honest static message ("Usually done within 8 days").

## 6. Success metrics
- **Primary:** support contacts per 100 waiting users. Target: at least an 18% drop vs the current app.
- **Guardrails:**
  - Date accuracy of at least 90%, monitored weekly with an alert below the line.
  - Abandonment before activation does not rise.
  - Time to activation does not rise.
  - Notification opt-out rate.

## 7. Rollout
1. **Now:** replace "24–48 hours" with the honest message, a copy change.
2. **Weeks 1–6:** build the tracker behind a feature flag.
3. **Week 7:** release to 10% of users, then 50%, then 100%, checking date accuracy at each step.

## 8. Dependencies and risks
- **Dependencies:** backend events for each stage change, including KRA and exchange status. Without them the tracker cannot update.
- **Risk:** missed dates cause more contacts than no date at all (+50% in the model). Mitigated by R2, R4 and the accuracy alert.
- **Risk:** showing internal stages could reveal operational detail. Stage names stay customer-friendly.

## 9. Open questions
- Can every stage be timestamped today, or does ops need tooling first?
