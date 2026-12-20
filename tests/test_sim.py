import sys, numpy as np; sys.path.insert(0, "src")
from sim import simulate, compare, CFG

def test_rates_valid_and_reproducible():
    a = simulate(5000, True, np.random.default_rng(1)); b = simulate(5000, True, np.random.default_rng(1))
    assert a.equals(b)
    assert (a.contacts >= 0).all() and a.wait_days.min() >= 1

def test_wait_distribution_matches_assumption():
    w = simulate(50000, False, np.random.default_rng(2)).wait_days
    assert 0.12 < (w > 5).mean() < 0.25 and 0.03 < (w > 10).mean() < 0.08

def test_no_effect_when_tracker_does_nothing():
    cfg = {**CFG, "support": {**CFG["support"], "treatment_before_date": 1.0, "treatment_after_missed": 1.0},
           "abandon": {**CFG["abandon"], "treatment_multiplier": 1.0}, "date_percentile": 0.9999}
    rng = np.random.default_rng(3)
    c, t = simulate(40000, False, rng, cfg), simulate(40000, False, rng, cfg)
    assert abs(compare(c, t, rng, 200)["rel_change"]) < 0.05

def test_date_accuracy_near_target():
    t = simulate(50000, True, np.random.default_rng(4))
    assert 0.88 < t.date_met.mean() < 0.95
