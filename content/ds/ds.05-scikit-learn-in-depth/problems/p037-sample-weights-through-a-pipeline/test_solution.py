import numpy as np

from solution import fit_weighted


def test_zero_weights_equal_dropping_the_rows(make_pipe, data):
    X, y = data
    w = np.ones(len(y))
    w[::4] = 0.0
    got = fit_weighted(make_pipe(), X, y, w)
    keep = w > 0
    want = make_pipe().fit(X[keep], y[keep])
    np.testing.assert_allclose(got[-1].coef_, want[-1].coef_, rtol=1e-8, err_msg="rows with weight 0 must not influence the fit: pass sample_weight to the ridge step (ridge__sample_weight=w).")
    np.testing.assert_allclose(got.predict(X[:5]), want.predict(X[:5]), rtol=1e-8)


def test_weights_change_the_fit(make_pipe, data):
    X, y = data
    w = np.linspace(0.1, 5.0, len(y))
    weighted = fit_weighted(make_pipe(), X, y, w)
    plain = make_pipe().fit(X, y)
    assert not np.allclose(weighted[-1].coef_, plain[-1].coef_), "the weights had no effect: were they passed to the ridge step?"


def test_integer_weights_equal_repeating_rows(make_pipe, data):
    X, y = data
    w = np.ones(len(y), dtype=int)
    w[:10] = 3
    got = fit_weighted(make_pipe(), X, y, w)
    rep = np.repeat(np.arange(len(y)), w)
    want = make_pipe().fit(X[rep], y[rep])
    np.testing.assert_allclose(got[-1].coef_, want[-1].coef_, rtol=1e-8, err_msg="a weight of 3 means the row counts three times.")


def test_returns_the_fitted_pipeline_it_was_given(make_pipe, data):
    X, y = data
    p = make_pipe()
    assert fit_weighted(p, X, y, np.ones(len(y))) is p, "return the same (now fitted) pipeline object."
