import numpy as np
from scipy import sparse
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import Normalizer

from solution import lsa

def lsa_corpus(seed=0, n_each=30):
    """Two topics with disjoint words, 30 documents each, then three probe documents at the end."""
    r = np.random.default_rng(seed)
    A = "refund card payment invoice charge receipt".split()
    B = "password login otp reset email code".split()
    docs = []
    for words in (A, B):
        for _ in range(n_each):
            docs.append(" ".join(r.choice(words, r.integers(4, 7), replace=False)))
    return docs + ["refund card", "invoice receipt", "password login"]      # probes: indices 60, 61, 62


def tfidf(seed=0):
    return TfidfVectorizer().fit_transform(lsa_corpus(seed))


def cos(Z, i, j):
    return float(Z[i] @ Z[j])


def test_shape_unit_rows_and_reproducibility():
    X = tfidf()
    Z = lsa(X, 2, seed=0)
    assert Z.shape == (X.shape[0], 2), "one k-dimensional row per document."
    assert np.allclose(np.linalg.norm(Z, axis=1), 1.0), "every row has length 1 (dot product = cosine)."
    assert np.array_equal(Z, lsa(X, 2, seed=0)), "the same seed gives the same embedding."


def test_equals_truncated_svd_plus_normalisation():
    X = tfidf(1)
    expected = Normalizer().fit_transform(TruncatedSVD(n_components=3, random_state=4).fit_transform(X))
    assert np.allclose(lsa(X, 3, seed=4), expected, atol=1e-9), "TruncatedSVD(n_components=k, random_state=seed).fit_transform(X), then scale each row to length 1."


def test_a_zero_row_stays_zero():
    X = sparse.vstack([tfidf(), sparse.csr_matrix((1, tfidf().shape[1]))]).tocsr()
    Z = lsa(X, 2)
    assert np.allclose(Z[-1], 0) and not np.isnan(Z).any(), "an empty document has no direction: keep zeros, do not divide by 0."


def test_documents_without_a_shared_word_become_similar():
    X = tfidf()
    assert float(X[60].multiply(X[61]).sum()) == 0.0, "(sanity) in TF-IDF space the two billing probes share no word: cosine 0."
    Z = lsa(X, 2)
    assert cos(Z, 60, 61) > 0.9, f"LSA cosine of the two billing probes is {cos(Z, 60, 61):.2f}: their words co-occur in the other documents, so they load on the same direction."
    assert abs(cos(Z, 60, 62)) < 0.2 and abs(cos(Z, 61, 62)) < 0.2, "a billing probe and the login probe stay far apart."
