import itertools

import numpy as np
import pytest
from scipy import sparse
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer

from solution import tfidf_scratch

import numpy as np
import pandas as pd
CLASS_WORDS = {
    "billing":  "invoice charge charged refund payment card billing receipt subscription price overcharged coupon renewal".split(),
    "login":    "password login log signin locked reset username verification email code otp access blocked".split(),
    "shipping": "delivery shipped courier tracking parcel package delayed address arrived warehouse dispatch shipment".split(),
    "bug":      "crash error freezes screen button loads slow bug broken update fails glitch stuck".split(),
}
SHARED = "account order app website customer please help issue problem support team".split()
FILLER = "the my i is a to and it for with on this that have has not can you we please thanks hello hi since today yesterday again".split()

def typo(w, r):
    """About 12% of longer words get a typing slip: swapped neighbours, a dropped letter or a doubled letter."""
    if len(w) > 4 and r.random() < 0.12:
        i = int(r.integers(1, len(w) - 2))
        kind = r.integers(3)
        if kind == 0:
            return w[:i] + w[i + 1] + w[i] + w[i + 2:]
        if kind == 1:
            return w[:i] + w[i + 1:]
        return w[:i] + w[i] + w[i:]
    return w

def make_tickets(n=2400, seed=0, agent_shortcut=None):
    """agent_shortcut: dict class -> probability that the ticket is handled by that class's 'usual' agent (a spurious signal)."""
    r = np.random.default_rng(seed)
    classes = list(CLASS_WORDS)
    agents = {"billing": "agent_asha", "login": "agent_ben", "shipping": "agent_chen", "bug": "agent_dev"}
    rows = []
    for _ in range(n):
        c = classes[r.integers(4)]
        other = classes[r.integers(4)]
        words = []
        for _ in range(r.integers(7, 16)):
            u = r.random()
            if u < 0.40:   words.append(r.choice(CLASS_WORDS[c]))
            elif u < 0.50: words.append(r.choice(CLASS_WORDS[other]))               # a second topic leaks in
            elif u < 0.65: words.append(r.choice(SHARED))
            else:          words.append(r.choice(FILLER))
        words = [typo(w, r) for w in words]
        text = " ".join(words).capitalize() + "."
        if agent_shortcut is not None:
            names = list(agents.values())
            a = agents[c] if r.random() < agent_shortcut else names[r.integers(4)]
            text += f" Handled by {a}"
        rows.append((text, c))
    return pd.DataFrame(rows, columns=["text", "label"])


def test_small_example():
    T, idf = tfidf_scratch(sparse.csr_matrix([[2, 0, 1], [0, 3, 1]]))
    assert np.allclose(idf, [np.log(3 / 2) + 1, np.log(3 / 2) + 1, 1.0]), "smoothed idf = ln((1 + N) / (1 + df)) + 1."
    assert np.allclose(T.toarray()[0], [0.942, 0, 0.335], atol=1e-3), "multiply the counts by idf, then scale the row to length 1."


@pytest.mark.parametrize("smooth,sublinear", list(itertools.product([True, False], [False, True])))
def test_equals_tfidf_transformer(smooth, sublinear):
    docs = make_tickets(500, seed=2)["text"]
    counts = CountVectorizer().fit_transform(docs)
    T, idf = tfidf_scratch(counts, smooth=smooth, sublinear=sublinear)
    ref = TfidfTransformer(smooth_idf=smooth, sublinear_tf=sublinear).fit(counts)
    assert sparse.issparse(T) and T.shape == counts.shape, "return a sparse matrix of the same shape."
    assert np.allclose(idf, ref.idf_, atol=1e-12), f"idf differs (smooth={smooth}): smoothed ln((1+N)/(1+df)) + 1, plain ln(N/df) + 1."
    assert abs(T - ref.transform(counts)).max() < 1e-12, f"the matrix differs (smooth={smooth}, sublinear={sublinear}): sublinear replaces count c by 1 + ln(c) BEFORE idf; the row norm comes last."


def test_rows_have_unit_length_and_empty_rows_stay_zero():
    counts = sparse.csr_matrix([[1, 2, 0], [0, 0, 0], [0, 1, 4]])
    T, _ = tfidf_scratch(counts)
    norms = np.sqrt(np.asarray(T.multiply(T).sum(axis=1)).ravel())
    assert np.allclose(norms, [1, 0, 1]), "non-empty rows have length 1; an empty row stays zero (no division by zero, no NaN)."
    assert not np.isnan(T.toarray()).any(), "an empty row must stay all zeros: guard the division by the row norm so no NaN appears."


def test_input_is_not_modified():
    counts = sparse.csr_matrix([[2, 0, 1], [0, 3, 1]], dtype=float)
    before = counts.toarray().copy()
    tfidf_scratch(counts, sublinear=True)
    assert np.array_equal(counts.toarray(), before), "work on a copy: the caller's count matrix must not change."
