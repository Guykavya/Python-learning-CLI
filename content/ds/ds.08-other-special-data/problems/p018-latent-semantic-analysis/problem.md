# Latent semantic analysis

Chapter section 7.2. Truncated SVD of the TF-IDF matrix finds a few directions in which words that **occur together** load on the same direction. Documents become short dense vectors, and two documents can become similar **even if they share no word**, because their words occur together elsewhere in the collection.
This is **latent semantic analysis (LSA)**.

Write `lsa(X, k, seed=0)` for a sparse TF-IDF matrix `X` (documents × words). Return `Z`, a dense array of shape `(n_documents, k)`:

1. `Z = TruncatedSVD(n_components=k, random_state=seed).fit_transform(X)`;
2. scale every row to Euclidean length 1 (a row of zeros stays zero), so that the dot product of two rows is their cosine similarity.

The tests use two topics with **disjoint** words (billing words, login words), 30 documents each, and three probes: `"refund card"`, `"invoice receipt"` (the same topic, **no shared word**) and `"password login"`. In TF-IDF space the first two have cosine 0.
In a 2-dimensional LSA space the same-topic probes should be very close (cosine above 0.9) and the cross-topic pair far apart (below 0.2).

<details><summary>The corpus the tests use</summary>

```python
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
```

</details>
