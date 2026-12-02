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
    def __init__(self, texts, k1=1.5, b=0.75):
        self.docs = [tokenize(t) for t in texts]

    def scores(self, query):
        q = set(tokenize(query))
        return [float(len(q & set(d))) for d in self.docs]

    def search(self, query, k=10):
        return sorted(enumerate(self.scores(query)), key=lambda p: -p[1])[:k]
