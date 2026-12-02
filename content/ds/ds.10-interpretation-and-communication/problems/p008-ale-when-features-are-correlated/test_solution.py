import numpy as np
import pandas as pd

from solution import ale_1d

CALL = lambda m, d: m(d)


def test_hand_example():
    X = pd.DataFrame({"a": [0.0, 1.0, 2.0, 3.0]})
    edges, ale = ale_1d(lambda d: d["a"].to_numpy() ** 2, X, "a", n_bins=2, predict=CALL)
    assert np.allclose(edges, [0, 1.5, 3]), "edges are quantiles of the feature."
    assert np.allclose(ale, [-3.375, -1.125, 5.625]), f"local effects 2.25 and 6.75, accumulated [0, 2.25, 9], then centred by the weighted average 3.375: got {ale}."


def test_linear_model_gives_a_straight_line_with_the_right_slope():
    r = np.random.default_rng(0)
    X = pd.DataFrame({"u": r.normal(size=2000), "v": r.normal(size=2000)})
    edges, ale = ale_1d(lambda d: 2.0 * d["u"].to_numpy() + d["v"].to_numpy(), X, "u", n_bins=10, predict=CALL)
    assert len(edges) == len(ale), "one ALE value per edge."
    assert np.allclose(np.diff(ale), 2.0 * np.diff(edges), atol=1e-9), "for f = 2u + v, every local effect is 2 * (bin width): the curve has slope 2."


def test_the_curve_is_centred_over_the_data():
    r = np.random.default_rng(1)
    X = pd.DataFrame({"u": r.normal(size=3000), "v": r.normal(size=3000)})
    edges, ale = ale_1d(lambda d: np.sin(d["u"].to_numpy()) + d["v"].to_numpy(), X, "u", n_bins=10, predict=CALL)
    centred = np.mean(np.interp(X["u"], edges, ale))
    assert abs(centred) < 0.02, f"the average of the curve over the rows should be about 0, got {centred:.3f}."


def correlated(n=4000, seed=0):
    r = np.random.default_rng(seed)
    x1 = r.uniform(-2, 2, n)                                                    # a bounded feature: no very wide tail bins
    return pd.DataFrame({"x1": x1, "x2": x1 + r.normal(0, 0.1, n)})          # x2 is almost a copy of x1


def test_ale_stays_flat_where_partial_dependence_does_not():
    X = correlated()
    f = lambda d: 5.0 * (d["x1"].to_numpy() - d["x2"].to_numpy()) ** 2        # the model only cares about the DIFFERENCE, which is always tiny in the data
    edges, ale = ale_1d(f, X, "x1", n_bins=10, predict=CALL)
    pdp = np.array([f(X.assign(x1=v)).mean() for v in edges])                  # partial dependence at the same points
    assert np.ptp(pdp) > 10, "(sanity) partial dependence sets x1 far from x2 and sees a huge effect."
    assert np.ptp(ale) < 0.5, f"ALE only moves x1 a little inside its bin, where x2 stays close: the curve is nearly flat, got a range of {np.ptp(ale):.2f}."


def test_does_not_modify_the_data_and_handles_repeated_values():
    X = pd.DataFrame({"a": [0.0] * 6 + [1.0, 2.0, 3.0, 4.0], "b": np.arange(10.0)})
    before = X.copy()
    edges, ale = ale_1d(lambda d: d["a"].to_numpy() + d["b"].to_numpy(), X, "a", n_bins=5, predict=CALL)
    assert X.equals(before) and len(edges) == len(ale) and len(edges) < 6, "repeated quantiles collapse into fewer bins (np.unique)."
