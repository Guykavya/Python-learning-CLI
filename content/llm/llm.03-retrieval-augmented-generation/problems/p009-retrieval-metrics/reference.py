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
