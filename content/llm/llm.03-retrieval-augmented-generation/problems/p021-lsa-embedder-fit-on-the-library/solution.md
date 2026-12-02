## Approach

The TF-IDF matrix says which words each document uses; its strongest few directions (the SVD) are **topics**: groups of words that tend to appear together. Projecting a text onto those directions places "refund" and "reimburse" close together because the library uses them in the same documents, which is how a paraphrased question can still find its passage.

## Code

```python
import re
from dataclasses import dataclass, field

STOPWORDS = frozenset("a an the and or but if of to in on at by for with from as is are was were be been it its this that these those "
                      "i you we they he she my your our their me do does did can could will would should may might have has had not no "
                      "what which who whom when where why how any there here".split())


def stem(word: str) -> str:
    """A very light stemmer: refunds -> refund, washing -> wash, returned -> return."""
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokenize(text: str, keep_stopwords: bool = False) -> list[str]:
    """Lowercase words and numbers (keeping decimals like 2.9 and minus signs on numbers), stemmed, stopwords removed."""
    words = re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())
    return [stem(w) for w in words if keep_stopwords or w not in STOPWORDS]

import json
import math
import zlib
from collections import Counter

import numpy as np


def _normalise(m: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return m / np.where(norms == 0, 1, norms)


class LSAEmbedder:
    """Latent semantic analysis: TF-IDF matrix, then keep its `dim` strongest directions (truncated SVD).
    Words that occur in similar contexts end up close together, so a query can match a passage that uses a RELATED word."""

    def __init__(self, dim: int = 48):
        self.dim, self.vocab, self.idf, self.components = dim, {}, None, None

    def _tfidf(self, texts: list[str]) -> np.ndarray:
        m = np.zeros((len(texts), len(self.vocab)))
        for row, text in enumerate(texts):
            for word, count in Counter(tokenize(text)).items():
                if word in self.vocab:
                    m[row, self.vocab[word]] = (1 + math.log(count)) * self.idf[self.vocab[word]]
        return m

    def fit(self, texts: list[str]) -> "LSAEmbedder":
        docs = [set(tokenize(t)) for t in texts]
        words = sorted(set().union(*docs))
        self.vocab = {w: i for i, w in enumerate(words)}
        df = np.array([sum(w in d for d in docs) for w in words])
        self.idf = np.log((1 + len(texts)) / (1 + df)) + 1
        _, _, vt = np.linalg.svd(self._tfidf(texts), full_matrices=False)
        self.components = vt[: min(self.dim, vt.shape[0])]
        return self

    def embed(self, texts: list[str]) -> np.ndarray:
        return _normalise(self._tfidf(texts) @ self.components.T)

    def save(self, path_prefix: str) -> None:
        np.savez(path_prefix + ".npz", idf=self.idf, components=self.components)
        with open(path_prefix + ".json", "w", encoding="utf-8") as f:
            json.dump({"vocab": self.vocab, "dim": self.dim}, f)

    @classmethod
    def load(cls, path_prefix: str) -> "LSAEmbedder":
        with open(path_prefix + ".json", encoding="utf-8") as f:
            meta = json.load(f)
        arrays = np.load(path_prefix + ".npz")
        e = cls(meta["dim"])
        e.vocab, e.idf, e.components = meta["vocab"], arrays["idf"], arrays["components"]
        return e
```

## Cost

Fit: an SVD of a documents × vocabulary matrix; embed: a matrix product.

## Another way

The chapter's LSA (fitted on its 37 chunks) clearly helped on paraphrased questions where BM25 failed, but it is still limited to what the library itself contains. A pretrained neural embedder (chapter section 5.3, optional) knows synonyms from huge corpora; whatever you use, refit or re-embed when the library changes, and save the fitted model with the index.
