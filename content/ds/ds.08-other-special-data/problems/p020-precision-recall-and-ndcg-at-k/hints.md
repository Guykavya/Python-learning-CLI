## Hint 1

Turn the first `k` items into a 0/1 list first; everything else is a function of that list and of the number of relevant items. What does the ideal list look like?

## Hint 2

```text
hits = [1 if item in relevant else 0 for item in rec[:k]]
ideal = dcg([1] * min(len(relevant), k))
precision = sum(hits)/k;  recall = sum(hits)/len(relevant) or 0;  hit = sum(hits) > 0;  ndcg = dcg(hits)/ideal or 0
```
