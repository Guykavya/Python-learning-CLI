## Hint 1

A dictionary of running sums. `enumerate(ranking, start=1)` gives the ranks. How do you sort by score descending and then by id ascending in one `sorted` call?

## Hint 2

```text
scores[item] = scores.get(item, 0) + 1 / (k + rank)
return sorted(scores.items(), key=lambda p: (-p[1], p[0]))
```
