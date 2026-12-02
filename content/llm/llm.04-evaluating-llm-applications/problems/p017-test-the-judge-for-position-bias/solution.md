## Approach

A bias is a **systematic** effect, so you test for it with an experiment that holds quality fixed and changes only the nuisance variable: compare two **equal** answers (position bias shows as a share of "A" above 0.5) and swap the order of **different** ones (an unbiased, accurate judge names the same answer both times). Counting a win only when both orders agree is the standard repair: it trades some ties for trustworthy preferences.

## Code

```python
def first_position_rate(judge, n):
    if n == 0:
        return 0.0
    return sum(judge.pairwise(1.0, 1.0) == "A" for _ in range(n)) / n


def position_flip_rate(judge, pairs):
    if not pairs:
        return 0.0
    flips = 0
    for x, y in pairs:
        v1, v2 = judge.pairwise(x, y), judge.pairwise(y, x)
        flips += v1 == v2
    return flips / len(pairs)


def debiased_preference(judge, pairs):
    out = {"x_wins": 0, "y_wins": 0, "ties": 0}
    for x, y in pairs:
        v1, v2 = judge.pairwise(x, y), judge.pairwise(y, x)
        if v1 == "A" and v2 == "B":
            out["x_wins"] += 1
        elif v1 == "B" and v2 == "A":
            out["y_wins"] += 1
        else:
            out["ties"] += 1
    return out
```

## Cost

Two judge calls per pair.

## Another way

The chapter shows the same two-step discipline for every judge: first measure agreement with human labels (p016), then test specific biases (position, length) with controlled pairs. A real judge has biases you did not plan for: keep a small human-labelled slice in every evaluation as the check on the checker.
