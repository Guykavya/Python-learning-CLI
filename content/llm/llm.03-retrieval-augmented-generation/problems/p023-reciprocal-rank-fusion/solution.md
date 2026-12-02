## Approach

Ranks are comparable across retrievers even when scores are not. The constant `k` (60 by convention) flattens the curve: being first in one list is good, being near the top in both is better. Items found by only one retriever still get a chance, which is the whole point of fusion.

## Code

```python
def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda p: (-p[1], p[0]))
```

## Cost

`O(total length of the rankings · log)`.

## Another way

Normalise each retriever's scores (min-max) and add them with weights: it needs tuning and breaks when a score distribution changes. RRF is the robust default; the chapter's hybrid uses it before a reranker.
