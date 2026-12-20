import sys, numpy as np; sys.path.insert(0, "src")
from sim import simulate, compare, sample_size, CFG
from scipy.stats import norm
rng = np.random.default_rng(2026)
# sizing: two comparisons -> Bonferroni alpha 0.025 each
pilot_h = simulate(60000, "honest", rng)
for inc in [0.10, 0.15, 0.20]:
    n = sample_size(pilot_h, inc, 0.025, 0.8)
    print(f"tracker vs honest, detect extra {inc:.0%} drop: {n:,} per arm -> enrol {int(np.ceil(3*n/CFG['daily_submissions']))} days")
n = sample_size(pilot_h, 0.15, 0.025, 0.8)
c, h, t = simulate(n, "control", rng), simulate(n, "honest", rng), simulate(n, "tracker", rng)
for name, a, b in [("honest vs current", c, h), ("tracker vs current", c, t), ("tracker vs honest", h, t)]:
    r = compare(a, b, rng)
    print(f"{name:20s} contacts/100 {r['control_per100']:.1f} -> {r['treatment_per100']:.1f} | change {r['rel_change']:+.1%} CI [{r['ci95'][0]:+.1%}, {r['ci95'][1]:+.1%}] p={r['p_value']:.4f} | abandon {r['abandon_control']:.1%}->{r['abandon_treatment']:.1%}")
print("date accuracy honest", round(h.date_met.mean(),3), "tracker", round(t.date_met.mean(),3))
print("median shown date: honest", h.shown_date.median(), "tracker", t.shown_date.median(), "| tracker users shown <=5 days:", f"{(t.shown_date<=5).mean():.0%}")
# robustness: repeat 30 times
res = np.array([[simulate(n,'honest',rng).contacts.mean(), simulate(n,'tracker',rng).contacts.mean(), simulate(n,'control',rng).contacts.mean()] for _ in range(30)])
print("over 30 repeats: honest vs current", f"{np.mean(res[:,0]/res[:,2]-1):+.1%}", "| tracker vs current", f"{np.mean(res[:,1]/res[:,2]-1):+.1%}", "| tracker vs honest", f"{np.mean(res[:,1]/res[:,0]-1):+.1%}")
