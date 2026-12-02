## Hint 1

The majority label comes from the **training** labels only. Why would using the test labels be cheating, even for a baseline?

## Hint 2

`"dull,".strip(".,!?")` is `"dull"`. Count with a loop or `sum(w in pos_words for w in words)`.

## Hint 3

```text
counts = Counter(y_train); best = max(counts.values()); label = min(l for l in counts if counts[l] == best)
keyword: score = n_pos - n_neg; prediction = 0 if score < 0 else 1
```
