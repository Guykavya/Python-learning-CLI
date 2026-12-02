## Hint 1

Build in this order and test each piece: the four features (compare with the p026 trace), the two retrievers on their own (the test tells you how many each should find), then fusion and reranking. Why must the reranking sort keep the fused order for ties?

## Hint 2

```text
keyword = [i for i, _ in bm25.search(q, pool)];  vector = [i for i, s in index.search(embed([q])[0], pool) if s > 0]
fused = [i for i, _ in rrf([keyword, vector])][:pool]
scored = sorted(((rerank_score(q, text_i, title_i), position, i) for position, i in enumerate(fused)), key=(-score, position));  return ids of the first k
```
