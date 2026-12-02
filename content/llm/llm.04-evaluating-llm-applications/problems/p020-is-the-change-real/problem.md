# Is the change real?

Chapter section 6.2. Four comparisons of a new system against the old one, each on the same questions. Of the questions that changed, `improved` got better and `worsened` got worse. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import math


def sign_test_p(improved, worsened):
    n = improved + worsened
    if n == 0:
        return 1.0
    k = min(improved, worsened)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


comparisons = [("A shorter prompt", 8, 1), ("B bigger chunks", 5, 3), ("C new reranker", 12, 4), ("D typo fix", 2, 0)]
for name, improved, worsened in comparisons:
    p = sign_test_p(improved, worsened)
    decision = "real" if p < 0.05 else "not proven"
    print(f"{name:<18} {improved:>2} better {worsened:>2} worse  p={p:.3f}  {decision}")
```

## Example

For 3 better and 0 worse: `n = 3`, `k = 0`, `p = C(3,0)/8 = 0.125`, doubled `0.25`: not proven.

## After you answer

C has 12 better and only 4 worse (3 to 1) and still is "not proven". What would you do to find out? What does the result for D say about tiny test sets?
