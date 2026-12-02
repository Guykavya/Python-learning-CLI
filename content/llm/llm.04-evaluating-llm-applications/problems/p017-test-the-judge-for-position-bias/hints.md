## Hint 1

All three functions ask the judge the same question in two orders. When the two verdicts name the same **letter**, the judge followed the position; when they name different letters, it followed the answer. Which comparison (`==` or `!=`) is a flip?

## Hint 2

```text
v1 = judge.pairwise(x, y);  v2 = judge.pairwise(y, x)
flip: v1 == v2;   x wins: v1 == "A" and v2 == "B";  y wins: v1 == "B" and v2 == "A";  else tie
first_position_rate: share of "A" over n calls of pairwise(1.0, 1.0)
```
