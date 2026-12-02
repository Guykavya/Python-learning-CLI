import numpy as np
import pytest
from scipy import stats

from solution import bootstrap_ci, paired_difference, sign_test_p


def test_sign_test_hand_checked_and_against_scipy():
    assert sign_test_p(8, 1) == pytest.approx(20 / 512), "n = 9, k = 1: (1 + 9) / 512 = 0.0195, doubled 0.0391."
    assert sign_test_p(5, 3) == pytest.approx(2 * 93 / 256) and sign_test_p(12, 4) == pytest.approx(2 * 2517 / 65536), "The sign test is two-sided: p = 2 * P(X <= min(improved, worsened)) for X ~ Binomial(n, 0.5), capped at 1."
    assert sign_test_p(0, 0) == 1.0 and sign_test_p(5, 5) == 1.0, "no change or a perfect split: p = 1 (capped)."
    for imp, wor in [(7, 2), (10, 0), (3, 9), (1, 1), (20, 11)]:
        assert sign_test_p(imp, wor) == pytest.approx(stats.binomtest(min(imp, wor), imp + wor, 0.5).pvalue, abs=1e-12), (imp, wor)
    assert sign_test_p(3, 9) == sign_test_p(9, 3), "two-sided: symmetric."


def test_bootstrap_ci_recipe_and_properties():
    v = [1, 0, 1, 1, 0, 1, 1, 1, 0, 1]
    lo, hi = bootstrap_ci(v, 1000, 7)
    rng = np.random.default_rng(7)
    arr = np.asarray(v, float)
    means = arr[rng.integers(0, 10, size=(1000, 10))].mean(axis=1)
    assert (lo, hi) == (float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))), "resample with replacement using the seeded numpy generator, as specified."
    assert lo <= np.mean(v) <= hi and isinstance(lo, float), "The interval must contain the observed mean and be plain Python floats: convert numpy values with float()."
    assert bootstrap_ci(v, 1000, 7) == (lo, hi), "same seed, same interval."
    big = bootstrap_ci(v * 20, 1000, 7)
    assert (big[1] - big[0]) < (hi - lo), "more data, narrower interval."
    assert bootstrap_ci([0.5] * 8) == (0.5, 0.5), "When every value is the same, every resample has the same mean, so the interval must collapse to that value."


def test_paired_difference_counts_and_unmatched():
    base = {f"c{i}": 0 for i in range(10)}
    new = {f"c{i}": 1 for i in range(8)} | {"c8": 0, "c9": 0}
    base["only_base"] = 1
    new["only_new"] = 1
    r = paired_difference(new, base, n_boot=500, seed=1)
    assert r["n"] == 10 and r["improved"] == 8 and r["worsened"] == 0 and r["ties"] == 2 and r["mean_diff"] == pytest.approx(0.8), "Count improved, worsened and ties on the shared ids only, and mean_diff as the average of new minus base."
    assert r["unmatched"] == ["only_base", "only_new"], "ids in only one run are reported, not silently averaged."
    assert r["verdict"] == "better" and r["ci_low"] > 0, "Eight wins and no losses must give the verdict 'better' with a lower bound above 0."


def test_paired_beats_unpaired_when_difficulty_varies():
    rng = np.random.default_rng(0)
    difficulty = rng.random(40)
    base = {f"c{i}": float(rng.random() > difficulty[i]) for i in range(40)}
    new = {k: min(1.0, v + (1.0 if i % 8 == 0 and v == 0 else 0.0)) for i, (k, v) in enumerate(base.items())}
    r = paired_difference(new, base, n_boot=1000, seed=2)
    assert r["worsened"] == 0 and r["improved"] >= 3 and r["verdict"] == "better", "a few clear improvements and no losses: the paired interval excludes 0 although the two averages overlap."


def test_unclear_worse_and_the_error():
    base = {f"c{i}": 1.0 for i in range(10)}
    mixed = {f"c{i}": (0.0 if i < 5 else 1.0) for i in range(10)} | {"c9": 0.0}
    assert paired_difference(mixed, base, 500, 3)["verdict"] == "worse", "More cases worse than better, with an interval entirely below 0, must give the verdict 'worse'."
    flat = {k: (1.0 if int(k[1:]) % 2 else 0.0) for k in base}
    flat_base = {k: (0.0 if int(k[1:]) % 2 else 1.0) for k in base}
    assert paired_difference(flat, flat_base, 500, 3)["verdict"] == "unclear", "five up and five down: the interval contains 0."
    with pytest.raises(ValueError):
        paired_difference({"a": 1}, {"b": 1})
