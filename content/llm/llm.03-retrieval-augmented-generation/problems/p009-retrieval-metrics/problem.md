# Retrieval metrics

Chapter section 3.2. Before tuning a retriever, measure it. A **ranking** is a list of item ids, best first; `relevant` is the set of ids that answer the question. Write the chapter's three metrics:

- `recall_at_k(ranking, relevant, k)`: **1.0 if at least one relevant id is among the first `k`**, else 0.0 (the "hit rate" form, right for questions with one answer);
- `reciprocal_rank(ranking, relevant)`: `1 / rank` of the **first** relevant id (rank 1 is the first position), 0.0 if there is none;
- `ndcg_at_k(ranking, relevant, k)`: `DCG / ideal DCG` with binary relevance. `DCG = Σ 1 / log2(i + 2)` over the positions `i = 0, 1, …` of the first `k` items that are relevant; the ideal puts `min(len(relevant), k)` relevant items at the top. If the ideal is 0 (no relevant ids), return 0.0.

`k` may be larger than the ranking.

## Example

```text
ranking [3, 1, 2, 5], relevant {2, 5}:  recall@1 = 0.0, recall@3 = 1.0, reciprocal rank = 1/3,
nDCG@4 = (1/log2 4 + 1/log2 5) / (1/log2 2 + 1/log2 3) = 0.5707
```
