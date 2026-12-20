# PM Brief: KYC Status Tracker (locked 20 Dec 2026)

**User and problem:** Priya, 24, a first-time investor in a Tier-2 city, has completed every KYC step but has seen "under verification" for days with no idea what is happening or when it will end. She calls support or gives up and moves to another app.

**Evidence:** 156 low-rated onboarding reviews (Groww, Angel One, Upstox, Paytm Money, last 12 months). About 34% are about waiting after submission (28%) or the app asking for KYC again after it was done (6%), the largest group. About 1 in 5 also mention being unable to reach support.

## User stories
- As a new user, I want to see which stage my application is at and the date it will be done, so I don't need to call support.
- As a new user, I want to be told the exact reason if a document is rejected, so I can fix it right away.
- As a support lead, I want fewer "where is my account?" tickets, so agents can handle real problems.
- As an ops lead, I want to see which applications are stuck and for how long, so I can clear the backlog.

## First version (v1)
- A status tracker: Submitted → Documents checked → e-Sign verified → Exchange activation → Active.
- **A single expected date** ("Active by 23 Dec"), set at the 90th percentile of predicted approval time so it is met about 90% of the time.
- A push or SMS update whenever the stage changes, and a proactive message if the date will be missed.

## Not in scope
Making approval faster (an ops change, given only as a recommendation), real user data, a support chatbot.

## Metrics
- **Primary metric for the experiment:** support contacts per 100 users waiting for approval.
- **Secondary:** share of users who give up before activation.
- **Guardrails:**
  - Time to activation must not get worse.
  - **Date accuracy:** the share of users approved by the date we showed them.

## Pre-registered decision rule
- **Ship:** support contacts fall by at least 18% (relative), the 95% confidence interval excludes zero, abandonment doesn't rise, and date accuracy is at least 90%.
- **Iterate:** contacts fall but date accuracy is below 90%.
- **Kill:** no significant drop in contacts.

## Risks
- A missed date makes users angrier than no date.
- Too many notifications feel like spam.
- Showing internal stages could expose operational detail.

## Roadmap
- **v1:** the tracker, the date and the updates.
- **v2:** specific rejection reasons with a fix-it button.
- **v3:** an ops dashboard of stuck applications.

## Decisions and trade-offs
- **Single date over a range:** clearer for the user. The cost is that the date has to be padded to the 90th percentile to stay accurate, so it looks later than the typical wait.
- **18% minimum effect:** [reason to be added by Avilash]
- **Status tracker over fixing approval speed:** UI cannot change operations speed. It reduces the cost of waiting instead.
