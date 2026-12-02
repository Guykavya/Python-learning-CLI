import numpy as np

from solution import paired


def data(n=300, acc_a=0.85, acc_b=0.70, seed=0):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 2, n)
    pa = np.where(rng.random(n) < acc_a, y, 1 - y)
    pb = np.where(rng.random(n) < acc_b, y, 1 - y)
    return pa, pb, y


def test_example_counts():
    y = np.array([1, 0, 1, 1, 0, 1, 0, 0])
    pa = np.array([1, 0, 1, 1, 0, 1, 1, 0])
    pb = np.array([1, 1, 0, 1, 0, 1, 1, 0])
    r = paired(pa, pb, y)
    assert set(r) >= {"diff", "only_A", "only_B", "ci"}, "return a dict with diff, only_A, only_B and ci."
    assert abs(r["diff"] - 0.25) < 1e-12, "diff = 7/8 - 5/8."
    assert (r["only_A"], r["only_B"]) == (2, 0), "only_A = A right and B wrong (2), only_B = the reverse (0)."


def test_identical_models():
    pa, _, y = data()
    r = paired(pa, pa.copy(), y)
    assert r["diff"] == 0.0 and r["only_A"] == r["only_B"] == 0, "For identical models the difference and both only-A / only-B counts must be 0."
    assert tuple(r["ci"]) == (0.0, 0.0), "identical predictions differ by 0 in every bootstrap sample: use the SAME indices for A and B."


def test_clearly_better_model():
    pa, pb, y = data()
    r = paired(pa, pb, y, n_boot=2000, seed=0)
    lo, hi = r["ci"]
    assert lo <= r["diff"] <= hi, "the interval must contain the observed difference."
    assert lo > 0, f"A is about 15 points better on 300 examples; the 95% interval ({lo:.3f}, {hi:.3f}) should exclude 0."


def test_reproducible_and_agrees_with_independent_bootstrap():
    pa, pb, y = data(acc_a=0.75, acc_b=0.72, seed=1)
    r1, r2 = paired(pa, pb, y, n_boot=2000, seed=5), paired(pa, pb, y, n_boot=2000, seed=5)
    assert tuple(r1["ci"]) == tuple(r2["ci"]), "the same seed must give the same interval."
    ca, cb = pa == y, pb == y
    idx = np.random.default_rng(99).integers(0, len(y), (4000, len(y)))
    d = ca[idx].mean(1) - cb[idx].mean(1)
    want = np.percentile(d, [2.5, 97.5])
    assert abs(r1["ci"][0] - want[0]) < 0.015 and abs(r1["ci"][1] - want[1]) < 0.015, (
        f"interval {tuple(round(v, 3) for v in r1['ci'])} vs about {tuple(want.round(3))}: resample examples (rows of n indices) "
        "and take the 2.5th and 97.5th percentiles (0-100 scale).")
