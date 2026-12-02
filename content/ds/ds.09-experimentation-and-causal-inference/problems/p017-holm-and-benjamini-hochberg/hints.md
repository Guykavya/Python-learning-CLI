## Hint 1

Both procedures start by sorting. Keep the sorting order (`np.argsort`) so you can write the flags back to the original positions. Which procedure stops at the first failure and which looks for the largest passing rank?

## Hint 2

```text
Holm: order = argsort(p); for rank, i in enumerate(order): if p[i] <= alpha/(m - rank): reject[i] = True else: break
BH:   below = flatnonzero(p[order] <= (1..m)/m * q);  reject the first below.max()+1 sorted p-values
```
