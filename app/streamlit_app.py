"""KYC Status Tracker: evidence, experiment and trade-offs. Simulated data only."""
import sys, pathlib, numpy as np, pandas as pd, plotly.express as px, streamlit as st
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from sim import simulate, compare, sample_size, CFG

st.set_page_config(page_title="KYC Status Tracker Lab", layout="wide")
st.title("KYC Status Tracker: experiment lab")
st.caption("A PM portfolio project by Avilash Hazra. Review data is real (public Play Store reviews). "
           "Experiment results are **simulated**; every number is an assumption listed in config.yaml.")

tab1, tab2, tab3, tab4 = st.tabs(["1 · Evidence", "2 · Experiment", "3 · Date trade-off", "4 · Test sizing"])

STEP_NAMES = {"W": "Waiting for approval", "U": "KYC failed (step unclear)", "S": "Selfie / camera",
              "O": "Sign-up / OTP", "P": "PAN / name mismatch", "L": "KYC done, app re-asks",
              "X": "Process friction", "B": "Bank / ₹1 check", "E": "e-Sign", "A": "Aadhaar / DigiLocker"}

with tab1:
    k = pd.read_csv(ROOT / "data/reviews_kyc_labeled.csv"); k = k[k.step != "N"]
    st.subheader(f"Where {len(k)} low-rated onboarding reviews point")
    st.write("Groww, Angel One, Upstox, Paytm Money · last 12 months · about 98,000 reviews filtered by keyword, then every match read and labelled by hand.")
    share = (k.step.map(STEP_NAMES).value_counts(normalize=True) * 100).round(1).reset_index()
    share.columns = ["Complaint", "% of reviews"]
    fig = px.bar(share, x="% of reviews", y="Complaint", orientation="h")
    fig.update_traces(marker_color=["#c0392b" if c in ("Waiting for approval", "KYC done, app re-asks") else "#95a5a6" for c in share.Complaint])
    fig.update_layout(yaxis=dict(autorange="reversed"), height=420); st.plotly_chart(fig, width="stretch")
    c1, c2 = st.columns(2)
    c1.metric("About the wait after submitting", f"{share.loc[share.Complaint.isin(['Waiting for approval','KYC done, app re-asks']), '% of reviews'].sum():.0f}%")
    c2.metric("Also mention unreachable support", f"{k.mentions_support.mean()*100:.0f}%")
    st.info("Caveat: users who wait after submitting are more likely to write a review than users who quit early, so this over-represents the wait.")
    with st.expander("Read the waiting-related reviews"):
        st.dataframe(k[k.step.isin(["W", "L"])][["app", "rating", "date", "text"]], width="stretch", hide_index=True)

@st.cache_data
def run_three_arm(seed, n):
    rng = np.random.default_rng(seed)
    arms = {a: simulate(n, a, rng) for a in ["control", "honest", "tracker"]}
    rows = []
    for name, a, b in [("Honest vs Current", "control", "honest"), ("Tracker vs Current", "control", "tracker"), ("Tracker vs Honest", "honest", "tracker")]:
        r = compare(arms[a], arms[b], rng, 500)
        rows.append({"Comparison": name, "Before (per 100)": round(r["control_per100"], 1), "After (per 100)": round(r["treatment_per100"], 1),
                     "Change": f"{r['rel_change']:+.1%}", "95% CI": f"{r['ci95'][0]:+.1%} to {r['ci95'][1]:+.1%}", "p-value": f"{r['p_value']:.4f}"})
    summ = pd.DataFrame({"Arm": ["Current", "Honest message", "Tracker"],
                         "Contacts per 100": [round(arms[a].contacts.mean() * 100, 1) for a in arms],
                         "Abandoned": [f"{arms[a].abandoned.mean():.1%}" for a in arms],
                         "Date accuracy": ["–", f"{arms['honest'].date_met.mean():.1%}", f"{arms['tracker'].date_met.mean():.1%}"]})
    return pd.DataFrame(rows), summ

with tab2:
    st.subheader("3-arm test: current vs honest message vs tracker")
    st.markdown("- **Current:** \"24–48 hours\"  \n- **Honest message:** \"Usually done within 8 days\" (right for 90% of users)  \n- **Tracker:** stages, plus a personalised date at the 90th percentile of each user's predicted wait")
    seed = st.number_input("Simulation seed (change it to see run-to-run variation)", value=2026, step=1)
    comp, summ = run_three_arm(int(seed), 8673)
    fig = px.bar(summ, x="Arm", y="Contacts per 100", text="Contacts per 100", color="Arm",
                 color_discrete_sequence=["#95a5a6", "#f39c12", "#27ae60"]); fig.update_layout(showlegend=False, height=360)
    c1, c2 = st.columns([1, 1.3]); c1.plotly_chart(fig, width="stretch"); c2.dataframe(summ, hide_index=True, width="stretch")
    st.dataframe(comp, hide_index=True, width="stretch")
    st.success("**Decision (rules written before the test):** ship the honest message now (nearly free, about −16%). "
               "Build the tracker: about −42% vs current (bar 18%) and about −31% vs the honest message (bar 15%).")

with tab3:
    st.subheader("How much should the date be padded?")
    st.write("A later date is right more often but looks worse to the user. A missed date causes **50% more** contacts than today (an assumption).")
    pct = st.slider("Show the date at this percentile of each user's predicted wait", 0.60, 0.99, 0.90, 0.01)
    @st.cache_data
    def pad(p):
        rng = np.random.default_rng(11); cfg = {**CFG, "date_percentile": p}
        c, t = simulate(20000, "control", rng, cfg), simulate(20000, "tracker", rng, cfg)
        return t.date_met.mean(), t.contacts.mean() / c.contacts.mean() - 1, t.shown_date.median()
    acc, chg, med = pad(pct)
    c1, c2, c3 = st.columns(3)
    c1.metric("Date accuracy", f"{acc:.1%}", "meets the 90% guardrail" if acc >= 0.9 else "fails the 90% guardrail", delta_color="normal" if acc >= 0.9 else "inverse")
    c2.metric("Support contacts vs current", f"{chg:+.1%}"); c3.metric("Typical date shown", f"{med:.0f} days")
    curve = pd.DataFrame([(p, *pad(p)[:2]) for p in np.arange(0.60, 1.0, 0.05).round(2)], columns=["percentile", "accuracy", "contact_change"])
    fig = px.line(curve, x="percentile", y="accuracy", markers=True); fig.add_hline(y=0.9, line_dash="dash", annotation_text="90% guardrail")
    fig.update_layout(height=320, yaxis_tickformat=".0%"); st.plotly_chart(fig, width="stretch")

with tab4:
    st.subheader("How many users, and how long?")
    mde = st.slider("Smallest extra drop worth detecting (tracker vs honest)", 0.05, 0.30, 0.15, 0.01)
    daily = st.number_input("KYC submissions per day", value=CFG["daily_submissions"], step=250)
    @st.cache_data
    def pilot(): return simulate(60000, "honest", np.random.default_rng(1))
    n = sample_size(pilot(), mde, 0.025, 0.8); enrol = int(np.ceil(3 * n / daily))
    c1, c2, c3 = st.columns(3)
    c1.metric("Users per arm", f"{n:,}"); c2.metric("Enrolment", f"{enrol} days"); c3.metric("Total, with 30-day follow-up", f"{enrol + 30} days")
    st.caption("Three arms, two comparisons, α = 0.025 each (Bonferroni), 80% power. The follow-up window, not the sample size, mostly sets the test length.")
