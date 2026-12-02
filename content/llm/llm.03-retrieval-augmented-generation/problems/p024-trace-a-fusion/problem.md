# Trace a fusion

Chapter section 6.2. Hand-trace reciprocal rank fusion of a keyword ranking and a vector ranking with a **small** `k = 1` (so the numbers are easy) and write **every line it prints**, in order, in `answer.txt`.

```python
def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda p: (-p[1], p[0]))

keyword = ["d1", "d2", "d3", "d4"]
vector = ["d3", "d1", "d5", "d2"]
for item, score in rrf([keyword, vector], k=1):
    print(f"{item} {score:.3f}")
```

## Example

`d4` appears only in the keyword list, at rank 4: its score is `1 / (1 + 4) = 0.200`.

## After you answer

`d3` is first in the vector ranking but ends second. Why? Which item would win with `k = 60` (compute only the top two)?
