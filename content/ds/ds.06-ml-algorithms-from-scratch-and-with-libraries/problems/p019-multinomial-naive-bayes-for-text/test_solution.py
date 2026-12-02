import numpy as np
import pytest
from sklearn.naive_bayes import MultinomialNB

from solution import MultinomialNBScratch


def corpus(seed, n=300, V=40):
    r = np.random.default_rng(seed)
    y = r.choice(["ham", "spam", "promo"], n, p=[0.5, 0.3, 0.2])
    rates = {c: r.dirichlet(np.ones(V) * 0.3) for c in ["ham", "spam", "promo"]}
    X = np.array([r.multinomial(r.integers(5, 30), rates[c]) for c in y])
    return X, y


def test_tiny_example():
    m = MultinomialNBScratch(alpha=1.0).fit(np.array([[2, 0], [0, 3]]), np.array([0, 1]))
    assert np.allclose(np.exp(m.feature_log_prob_), [[0.75, 0.25], [0.2, 0.8]]), "add alpha to every count, then divide by the class total (which now includes alpha * V)."
    assert np.allclose(np.exp(m.class_log_prior_), [0.5, 0.5]), "class_log_prior_ must be the log of the share of documents per class: log 0.5 each here."


@pytest.mark.parametrize("alpha", [1.0, 0.1])
@pytest.mark.parametrize("seed", [0, 1])
def test_matches_sklearn(alpha, seed):
    X, y = corpus(seed)
    ours = MultinomialNBScratch(alpha=alpha).fit(X, y)
    sk = MultinomialNB(alpha=alpha).fit(X, y)
    assert list(ours.classes_) == list(sk.classes_), "classes_ must be the sorted unique labels, as in scikit-learn."
    assert np.allclose(ours.feature_log_prob_, sk.feature_log_prob_, atol=1e-10), "word log-probabilities differ: (count + alpha) / (class total + alpha * V)."
    assert np.allclose(ours.class_log_prior_, sk.class_log_prior_, atol=1e-12), "class_log_prior_ = log of the share of documents in each class."
    Xn, _ = corpus(seed + 10, n=50)
    assert np.allclose(ours.predict_log_proba(Xn), sk.predict_log_proba(Xn), atol=1e-9), "normalise the joint log-likelihood with logsumexp."
    assert np.allclose(ours.predict_proba(Xn), sk.predict_proba(Xn), atol=1e-10), "predict_proba differs: exponentiate the normalised log-probabilities (rows sum to 1)."
    assert np.array_equal(ours.predict(Xn), sk.predict(Xn)), "predicted labels differ from scikit-learn: take the class with the largest log-probability."


def test_unseen_word_does_not_veto():
    X = np.array([[3, 0, 1], [2, 0, 2], [0, 4, 1]])
    m = MultinomialNBScratch(alpha=1.0).fit(X, np.array([0, 0, 1]))
    p = m.predict_proba(np.array([[5, 1, 0]]))
    assert np.all(np.isfinite(p)) and p[0, 0] > 0.9, "word 1 never appears in class 0, but smoothing keeps its probability above 0, so five counts of word 0 still win."
