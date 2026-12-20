import sys, numpy as np, json; sys.path.insert(0, "src")
from sim import simulate, compare, sample_size, CFG
rng = np.random.default_rng(2026); dr = CFG["decision_rule"]
pilot = simulate(50000, False, rng)
n = sample_size(pilot, dr["min_relative_drop"], dr["alpha"], dr["power"])
days = int(np.ceil(2 * n / CFG["daily_submissions"]))
print(f"control contacts/100 users: {100*pilot.contacts.mean():.1f} | share who contact: {(pilot.contacts>0).mean():.1%}")
print(f"sample size per group: {n:,} -> enrolment {days} days + {CFG['max_follow_up_days']} days follow-up")
# A/A: how often does 'no change' look significant?
fp = sum(compare(simulate(n, False, rng), simulate(n, False, rng), rng, 1)["p_value"] < 0.05 for _ in range(200))
print(f"A/A false positives: {fp}/200 = {fp/2:.1f}%")
# Real test
c, t = simulate(n, False, rng), simulate(n, True, rng)
r = compare(c, t, rng); print(json.dumps({k: (np.round(v, 4).tolist() if not isinstance(v, str) else v) for k, v in r.items()}, indent=1))
print("activation median days  control", c.wait_days.median(), "treatment", t.wait_days.median())
# Date accuracy across 30 repeated tests at different padding levels
for pct in [0.85, 0.90, 0.92, 0.95]:
    cfg = {**CFG, "date_percentile": pct}; accs, drops = [], []
    for _ in range(30):
        cc, tt = simulate(n, False, rng, cfg), simulate(n, True, rng, cfg)
        accs.append(tt.date_met.mean()); drops.append(tt.contacts.mean()/cc.contacts.mean()-1)
    print(f"pad to p{int(pct*100)}: date accuracy {np.mean(accs):.1%} (fails >=90% in {np.mean(np.array(accs)<0.9):.0%} of tests) | contact change {np.mean(drops):+.1%} | median shown days {np.median(tt.shown_date):.0f}")
