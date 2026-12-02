## Approach

Three views of one ranking: did we find it at all (recall@k), how soon (reciprocal rank, averaged as MRR over questions), and how close is the whole top-k to ideal (nDCG). For a RAG system recall@k matters most: an answer that is not retrieved cannot be used.

## Code

```python
import math


def recall_at_k(ranking: list, relevant: set, k: int) -> float:
    """1.0 if at least one relevant item is in the top k (the standard 'hit rate' form, right for one-answer questions)."""
    return 1.0 if any(r in relevant for r in ranking[:k]) else 0.0


def reciprocal_rank(ranking: list, relevant: set) -> float:
    """1/rank of the first relevant item, 0 if none: the first right answer at rank 1 scores 1, at rank 4 scores 0.25."""
    for rank, item in enumerate(ranking, start=1):
        if item in relevant:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(ranking: list, relevant: set, k: int) -> float:
    dcg = sum(1.0 / math.log2(i + 2) for i, r in enumerate(ranking[:k]) if r in relevant)
    ideal = sum(1.0 / math.log2(i + 2) for i in range(min(len(relevant), k)))
    return dcg / ideal if ideal else 0.0
```

## Cost

`O(k)` each.

## Another way

The textbook recall@k is the **fraction** of relevant items found (`|top-k ∩ relevant| / |relevant|`); the chapter uses the hit-rate form because most of its questions have one answering passage. Say which one you report.
