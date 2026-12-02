## Hint 1

Both filters start from the same ordered list (probability descending, name ascending for ties). What differs is **when you stop**: after `k` tokens, or when the running total reaches `p`. What do both do at the end?

## Hint 2

```text
ordered = sorted(items, key = (-probability, token))
top_k: ordered[:k];  top_p: add tokens one by one, stop when total >= p - 1e-9
renormalise: divide every kept probability by their sum
```
