import itertools

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from solution import counterfactual

sig = lambda z: 1 / (1 + np.exp(-z))
NAMES = ["a", "b", "c"]


def model(A):
    A = np.atleast_2d(A)
    return sig(2 * A[:, 0] + A[:, 1] + 0.5 * A[:, 2] - 4)


def test_the_hand_example():
    p0, best = counterfactual(lambda A: sig(2 * A[:, 0] + A[:, 1] - 4), np.array([2.0, 1.0]), ["a", "b"], {"a": 0.0, "b": 0.0}, 0.5, np.ones(2), steps=5)
    assert abs(p0 - sig(1.0)) < 1e-12 and best is not None, "the first value is the probability of the original row, and a change that crosses the cutoff must be found."
    cost, changes, p1 = best
    assert list(changes) == ["a"] and abs(changes["a"][1] - 1.0) < 1e-12 and abs(cost - 1.0) < 1e-12 and p1 < 0.5, f"the cheapest single change: a from 2 to 1.0 (cost 1.0), got {best}."


def test_already_approved_applicants_get_nothing():
    p0, best = counterfactual(lambda A: np.full(len(A), 0.05), np.array([0.0, 0.0]), ["a", "b"], {"a": -1.0}, 0.2, np.ones(2))
    assert best is None and abs(p0 - 0.05) < 1e-12, "an applicant below the cutoff needs no counterfactual."


def test_crosses_the_cutoff_touches_only_actionable_features_and_only_lowers():
    x = np.array([3.0, 1.0, 2.0])
    p0, best = counterfactual(model, x, NAMES, {"a": 0.0, "b": 0.0}, 0.3, np.ones(3), steps=7)
    assert p0 > 0.3 and best is not None, "the original probability must be above the cutoff and a counterfactual must be found by changing the actionable features."
    cost, changes, p1 = best
    assert p1 < 0.3 and p1 == pytest.approx(float(model(_apply(x, changes, NAMES))[0])), "the reported probability is the model's probability at the new point, and it is below the cutoff."
    assert set(changes) <= {"a", "b"}, "feature c is not actionable and must not be changed."
    assert all(new < old for old, new in changes.values()), "actionable features are only lowered."
    assert x.tolist() == [3.0, 1.0, 2.0], "do not change the caller's x."


def _apply(x, changes, names):
    z = x.copy()
    for n, (old, new) in changes.items():
        z[names.index(n)] = new
    return z[None, :]


def brute_force(x, actionable, cutoff, scale, steps, max_features):
    """An independent oracle: the cheapest valid change over the smallest number of features."""
    grids = {n: np.linspace(x[NAMES.index(n)], min(x[NAMES.index(n)], actionable[n]), steps)[1:] for n in actionable}
    for k in range(1, max_features + 1):
        best = None
        for combo in itertools.combinations(sorted(actionable), k):
            for vals in itertools.product(*[grids[c] for c in combo]):
                z = x.copy()
                for c, v in zip(combo, vals):
                    z[NAMES.index(c)] = v
                if model(z[None, :])[0] < cutoff:
                    cost = sum(abs(z[NAMES.index(c)] - x[NAMES.index(c)]) / scale[NAMES.index(c)] for c, v in zip(combo, vals))
                    best = cost if best is None or cost < best else best
        if best is not None:
            return k, best
    return None


def test_finds_the_cheapest_change_with_the_fewest_features_and_uses_the_scale():
    x = np.array([3.0, 3.0, 2.0])
    for scale in (np.ones(3), np.array([1.0, 0.1, 1.0])):                     # a cheap-to-move b flips the answer when its scale is small
        want = brute_force(x, {"a": 0.0, "b": 0.0}, 0.3, scale, 6, 2)
        p0, best = counterfactual(model, x, NAMES, {"a": 0.0, "b": 0.0}, 0.3, scale, steps=6, max_features=2)
        assert best is not None and len(best[1]) == want[0] and abs(best[0] - want[1]) < 1e-9, f"scale {scale}: expected {want[0]} feature(s) at cost {want[1]:.4f}, got {best and (len(best[1]), round(best[0], 4))}."


def test_two_features_are_used_only_when_one_is_not_enough():
    x = np.array([3.0, 3.0, 2.0])
    p0, one = counterfactual(model, x, NAMES, {"a": 0.6, "b": 0.6}, 0.3, np.ones(3), steps=4, max_features=1)
    assert one is None, "with the floors at 0.6 neither feature alone can reach the cutoff in this model."
    p0, two = counterfactual(model, x, NAMES, {"a": 0.6, "b": 0.6}, 0.3, np.ones(3), steps=4, max_features=2)
    assert two is not None and set(two[1]) == {"a", "b"} and two[2] < 0.3, "both features together can."


def test_a_floor_above_the_current_value_never_raises_a_feature():
    x = np.array([3.0, 1.0, 2.0])
    p0, best = counterfactual(model, x, NAMES, {"a": 0.0, "b": 10.0}, 0.3, np.ones(3), steps=4, max_features=2)
    assert best is not None and set(best[1]) == {"a"} and best[1]["a"][1] < 3.0, "min(current, floor): the floor 10 for b is above today's value 1, so b stays where it is and a does the work."


def test_with_a_fitted_model_end_to_end():
    r = np.random.default_rng(0)
    X = r.normal(size=(400, 3))
    y = (X[:, 0] + 0.5 * X[:, 1] + r.normal(0, 0.5, 400) > 0.5).astype(int)
    clf = LogisticRegression().fit(X, y)
    pp = lambda A: clf.predict_proba(A)[:, 1]
    p0, best = counterfactual(pp, np.array([2.0, 1.0, 0.7]), NAMES, {"a": -1.0, "b": -1.0}, 0.5, X.std(axis=0))
    assert p0 > 0.5 and best is not None and best[2] < 0.5 and set(best[1]) <= {"a", "b"}, "the counterfactual must start above the cutoff, end below it, and change only the actionable features a and b."
