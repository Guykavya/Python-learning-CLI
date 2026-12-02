## Approach

Three ideas in one formula: a term that occurs everywhere tells you little (IDF), the tenth repeat of a term adds less than the first (the `tf / (tf + k1·…)` saturation), and a match in a short document is more telling than the same match in a long one (`b`). Posting lists make scoring proportional to the matches, not to the library.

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


import math
from collections import Counter, defaultdict

class BM25:
    def __init__(self, texts: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = [tokenize(t) for t in texts]
        self.n = len(self.docs)
        self.avg_len = sum(len(d) for d in self.docs) / max(1, self.n)
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)        # word -> [(doc index, count)]
        for i, doc in enumerate(self.docs):
            for word, count in Counter(doc).items():
                self.postings[word].append((i, count))
        self.idf = {w: math.log(1 + (self.n - len(p) + 0.5) / (len(p) + 0.5)) for w, p in self.postings.items()}

    def scores(self, query: str) -> list[float]:
        out = [0.0] * self.n
        for word in set(tokenize(query)):
            for i, tf in self.postings.get(word, ()):
                length_norm = 1 - self.b + self.b * len(self.docs[i]) / self.avg_len
                out[i] += self.idf[word] * tf * (self.k1 + 1) / (tf + self.k1 * length_norm)
        return out

    def search(self, query: str, k: int = 10) -> list[tuple[int, float]]:
        ranked = sorted(enumerate(self.scores(query)), key=lambda p: -p[1])
        return [(i, s) for i, s in ranked[:k] if s > 0]
```

## Cost

Building: `O(total tokens)`; a query: `O(postings of its terms)`.

## Another way

SQLite FTS5 has BM25 built in (`ORDER BY bm25(fts)`, problem p011); search engines like Elasticsearch and OpenSearch use it as the default ranking. The IDF variant with the `1 +` inside the log never goes negative, even for a term in every document.
