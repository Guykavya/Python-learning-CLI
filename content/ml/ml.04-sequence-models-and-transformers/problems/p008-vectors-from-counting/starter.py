import numpy as np


def cooccurrence(sentences, window=1):
    """sentences: list of strings of space-separated words. Returns (vocab, C)."""
    vocab = sorted({w for s in sentences for w in s.split()})
    return vocab, np.zeros((len(vocab), len(vocab)), dtype=np.int64)          # TODO: count the neighbours


def ppmi(C):
    """Positive pointwise mutual information of a count matrix, as floats; 0 where the count is 0."""
    return np.zeros(np.shape(C))                                               # TODO


def nearest(word, vocab, M, k=1):
    """The k words whose rows of M have the highest cosine similarity with word's row (excluding word). Ties: vocab order."""
    return [w for w in vocab if w != word][:k]                                 # TODO
