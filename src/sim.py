"""Simulate users waiting for KYC approval, with or without the status tracker."""
import numpy as np, pandas as pd, yaml
from scipy.stats import norm

CFG = yaml.safe_load(open(__file__.rsplit("/src/", 1)[0] + "/config.yaml"))

def simulate(n, treatment, rng, cfg=CFG):
    """treatment: False/"control", "honest" (static realistic message), True/"tracker"."""
    arm = {False: "control", True: "tracker"}.get(treatment, treatment)
    a, s, ab = cfg["approval_time"], cfg["support"], cfg["abandon"]
    total_sd, resid_sd = a["sigma"], a["model_residual_sd"]
    # predicted median per user (what the date model knows) + what it can't know
    log_pred = np.log(a["median_days"]) + rng.normal(0, np.sqrt(total_sd**2 - resid_sd**2), n)
    wait = np.ceil(np.exp(log_pred + rng.normal(0, resid_sd, n)))           # true days to approval
    shown_date = np.ceil(np.exp(log_pred + norm.ppf(cfg["date_percentile"]) * resid_sd))
    contacts = np.zeros(n, int); abandoned = np.zeros(n, bool); active = np.ones(n, bool)
    for day in range(1, cfg["max_follow_up_days"] + 1):
        waiting = active & (day < wait)                  # approved on day == wait
        if not waiting.any(): break
        if arm == "honest":
            p = np.where(day <= cfg["honest_message_days"], s["base_daily_prob"],
                         s["base_daily_prob"] * s["overdue_multiplier"] * s["treatment_after_missed"])
            q = ab["base_daily_prob"]
        elif arm == "tracker":
            p = np.where(day <= shown_date, s["base_daily_prob"] * s["treatment_before_date"],
                         s["base_daily_prob"] * s["overdue_multiplier"] * s["treatment_after_missed"])
            q = ab["base_daily_prob"] * ab["treatment_multiplier"]
        else:
            p = np.where(day <= cfg["promised_days_control"], s["base_daily_prob"],
                         s["base_daily_prob"] * s["overdue_multiplier"])
            q = ab["base_daily_prob"]
        contacts += (waiting & (rng.random(n) < p))
        quit_now = waiting & (rng.random(n) < q)
        abandoned |= quit_now; active &= ~quit_now
    if arm == "honest": shown_date = np.full(n, float(cfg["honest_message_days"]))
    shown = arm != "control"
    return pd.DataFrame({"wait_days": wait, "shown_date": shown_date if shown else np.nan,
                         "contacts": contacts, "abandoned": abandoned,
                         "date_met": (wait <= shown_date) if shown else np.nan})

def compare(c, t, rng, n_boot=1000):
    """Relative change in contacts per user (treatment vs control) with a bootstrap 95% CI."""
    mc, mt = c.contacts.mean(), t.contacts.mean()
    cc, tc = c.contacts.values, t.contacts.values
    boots = [tc[rng.integers(0, len(tc), len(tc))].mean() / cc[rng.integers(0, len(cc), len(cc))].mean() - 1
             for _ in range(n_boot)]
    se = np.sqrt(cc.var(ddof=1) / len(cc) + tc.var(ddof=1) / len(tc))
    return {"control_per100": 100 * mc, "treatment_per100": 100 * mt, "rel_change": mt / mc - 1,
            "ci95": tuple(np.percentile(boots, [2.5, 97.5])),
            "p_value": 2 * (1 - norm.cdf(abs(mt - mc) / se)),
            "abandon_control": c.abandoned.mean(), "abandon_treatment": t.abandoned.mean(),
            "date_accuracy": t.date_met.mean() if t.date_met.notna().any() else np.nan}

def sample_size(c, rel_drop, alpha, power):
    """Users per group to detect a relative drop in mean contacts per user."""
    mu, var = c.contacts.mean(), c.contacts.var(ddof=1)
    delta = rel_drop * mu
    return int(np.ceil(2 * (norm.ppf(1 - alpha / 2) + norm.ppf(power)) ** 2 * var / delta ** 2))
