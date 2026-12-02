## Approach

Each retriever is good at what the other misses: BM25 finds the codes, numbers and names; the embedder finds paraphrases. Rank fusion merges the two lists without comparing their scores; the reranker then looks at the question and each candidate together and pushes exact matches (title, phrase, numbers) up. For a paraphrase, the reranker scores everything 0 and the fused order decides, which is why ties must keep that order.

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

import numpy as np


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


def _normalise(m: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return m / np.where(norms == 0, 1, norms)


class VectorIndex:
    """Brute-force nearest-neighbour search: cosine similarity of the query against every stored vector."""

    def __init__(self, vectors: np.ndarray):
        self.vectors = _normalise(np.asarray(vectors, dtype=float))

    def search(self, query_vec: np.ndarray, k: int = 10, allowed: np.ndarray | None = None) -> list[tuple[int, float]]:
        sims = self.vectors @ _normalise(np.asarray(query_vec, dtype=float))
        if allowed is not None:
            sims = np.where(allowed, sims, -np.inf)                 # a metadata filter removes candidates BEFORE ranking
        order = np.argsort(-sims)[:k]
        return [(int(i), float(sims[i])) for i in order if np.isfinite(sims[i])]


def rrf(rankings: list[list[int]], k: int = 60) -> list[tuple[int, float]]:
    """Reciprocal rank fusion: an item's score is the sum over rankings of 1 / (k + rank). Uses ranks only, so it needs no
    score normalisation between very different scorers (BM25 scores and cosines live on different scales)."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda p: -p[1])

def rerank_features(query: str, text: str, title: str = "") -> dict[str, float]:
    """Cheap signals a second-stage scorer can see because it looks at the query and ONE passage together."""
    q = tokenize(query)
    t = tokenize(text)
    tset = set(t) | set(tokenize(title))              # a passage inherits the words of its document title
    if not q:
        return {"coverage": 0.0, "bigrams": 0.0, "title": 0.0, "numbers": 0.0}
    coverage = sum(w in tset for w in set(q)) / len(set(q))
    q_bi = {(a, b) for a, b in zip(q, q[1:])}
    t_bi = {(a, b) for a, b in zip(t, t[1:])}
    bigrams = len(q_bi & t_bi) / len(q_bi) if q_bi else 0.0
    title_overlap = len(set(q) & set(tokenize(title))) / len(set(q))
    q_nums = {w for w in q if w.lstrip("-")[:1].isdigit()}
    numbers = (len(q_nums & tset) / len(q_nums)) if q_nums else 0.0
    return {"coverage": coverage, "bigrams": bigrams, "title": title_overlap, "numbers": numbers}


WEIGHTS = {"coverage": 1.0, "bigrams": 0.6, "title": 0.4, "numbers": 0.3}


def rerank_score(query: str, text: str, title: str = "") -> float:
    f = rerank_features(query, text, title)
    return sum(WEIGHTS[k] * v for k, v in f.items())


class HybridRetriever:
    def __init__(self, chunks, embedder, pool=10):
        self.chunks, self.embedder, self.pool = chunks, embedder, pool
        texts = [f"{c['title']}. {c['text']}" for c in chunks]
        self.bm25 = BM25(texts)
        self.index = VectorIndex(embedder.embed(texts))

    def keyword(self, query):
        return [i for i, _ in self.bm25.search(query, self.pool)]

    def vector(self, query):
        return [i for i, s in self.index.search(self.embedder.embed([query])[0], self.pool) if s > 0]

    def search(self, query, k=3):
        fused = [i for i, _ in rrf([self.keyword(query), self.vector(query)])][: self.pool]
        scored = sorted(((rerank_score(query, self.chunks[i]["text"], self.chunks[i]["title"]), pos, i) for pos, i in enumerate(fused)),
                        key=lambda t: (-t[0], t[1]))
        return [self.chunks[i]["id"] for _, _, i in scored[:k]]
```

## Cost

One BM25 search, one vector search and `pool` rerank computations per question.

## Another way

The chapter's measurements on its Kestrel library (with the LSA embedder): hybrid fusion was at least as good as the better single retriever on both the ordinary and the paraphrased questions, and the reranker improved recall@1. In production the reranker is usually a cross-encoder model; the structure of the pipeline is the same.
