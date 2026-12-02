# Reciprocal rank fusion

Chapter section 6.2. Keyword and vector search give rankings whose **scores** are not comparable (a BM25 score of 7.3 and a cosine of 0.81). **Reciprocal rank fusion** uses only the ranks: an item's fused score is the sum, over the rankings it appears in, of `1 / (k + rank)`, with ranks starting at 1.

Write `rrf(rankings, k=60)` returning a list of `(item, score)` pairs, best first. An item that appears in only one ranking still appears (with that ranking's contribution). **Ties are broken by the item id** (ascending), so the result does not depend on the order of the input lists.

## Example

```text
rrf([[1, 2, 3], [3, 1]])   ->  [(1, 1/61 + 1/62), (3, 1/63 + 1/61), (2, 1/62)]
```
