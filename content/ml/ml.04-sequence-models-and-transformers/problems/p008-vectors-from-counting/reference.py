import numpy as np


def cooccurrence(sentences, window=1):
    """sentences: list of strings of space-separated words. Returns (vocab, C)."""
    toks = [s.split() for s in sentences]
    vocab = sorted({w for t in toks for w in t})
    idx = {w: i for i, w in enumerate(vocab)}
    C = np.zeros((len(vocab), len(vocab)), dtype=np.int64)
    for t in toks:
        for i, w in enumerate(t):
            for j in range(max(0, i - window), min(len(t), i + window + 1)):
                if j != i:
                    C[idx[w], idx[t[j]]] += 1
    return vocab, C


def ppmi(C):
    """Positive pointwise mutual information of a count matrix, as floats; 0 where the count is 0."""
    C = np.asarray(C, dtype=float)
    total = C.sum()
    pw = C.sum(1, keepdims=True) / total
    pc = C.sum(0, keepdims=True) / total
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log((C / total) / (pw @ pc))
    pmi[~np.isfinite(pmi)] = 0.0
    return np.maximum(pmi, 0.0)


def nearest(word, vocab, M, k=1):
    """The k words whose rows of M have the highest cosine similarity with word's row (excluding word). Ties: vocab order."""
    M = np.asarray(M, dtype=float)
    i = vocab.index(word)
    unit = M / (np.linalg.norm(M, axis=1, keepdims=True) + 1e-12)
    sims = unit @ unit[i]
    order = sorted((j for j in range(len(vocab)) if j != i), key=lambda j: (-sims[j], j))
    return [vocab[j] for j in order[:k]]
