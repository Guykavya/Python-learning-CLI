# Trace the reranker

Chapter section 6.2. After fusion, a **reranker** looks at the question and **one** passage together and computes cheap features: **coverage** (share of the question's distinct terms found in the passage or its title), **bigrams** (share of the question's adjacent term pairs that also appear adjacent in the passage), **title** (share of the question's terms in the title), **numbers** (share of the question's numbers found). The score is a weighted sum. Hand-trace the program below (it includes the chapter's `stem` and `tokenize`: watch the stop words and the suffix rule) and write **every line it prints**, in order, in `answer.txt`.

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


query = "How long does a refund take?"
candidates = [
    ("c1", "Returns and Refunds Policy", "Refunds take up to 7 business days."),
    ("c2", "Shipping and Delivery", "Standard shipping takes 3-5 business days."),
    ("c3", "Warranty Terms", "A refund or repair takes a long time if parts are missing."),
    ("c4", "Refund FAQ", "How long? Refunds take 7 days, refund requests take longer."),
]
print("query terms:", tokenize(query))
scored = []
for name, title, text in candidates:
    f = rerank_features(query, text, title)
    s = rerank_score(query, text, title)
    scored.append((s, name))
    print(f"{name}: coverage {f['coverage']:.2f} bigrams {f['bigrams']:.2f} title {f['title']:.2f} numbers {f['numbers']:.2f} -> {s:.2f}")
print("order:", [name for s, name in sorted(scored, key=lambda p: -p[0])])
```

## Example

`tokenize("Refunds take up to 7 business days.")` is `["refund", "take", "up", "7", "busines", "day"]`: `to` is a stop word, `business` loses its final `s` (7 letters remain), `days` becomes `day`.
