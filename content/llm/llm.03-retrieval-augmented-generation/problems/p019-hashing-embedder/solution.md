## Approach

Feature hashing turns a bag of words into a fixed-size vector without a vocabulary. The random sign makes collisions (two words in one slot) cancel on average instead of always adding up; the log damps repeated words. It is fast and needs no training, but it only matches **the same words**: it knows nothing about synonyms.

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


class HashingEmbedder:
    """Each word is hashed to one of `dim` slots (with a +/- sign to cancel collisions). No training, no vocabulary."""

    def __init__(self, dim: int = 256):
        self.dim = dim

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim))
        for row, text in enumerate(texts):
            for word, count in Counter(tokenize(text)).items():
                h = zlib.crc32(word.encode())
                out[row, h % self.dim] += (1 if (h >> 16) & 1 else -1) * (1 + math.log(count))
        return _normalise(out)
```

## Cost

`O(tokens)` per text.

## Another way

The chapter's LSA embedder (p021) learns from the library which words occur together; neural embedding models learn meaning from huge corpora. Whatever you use, the same embedder must embed the documents and the queries, and it must be **deterministic** across processes.
