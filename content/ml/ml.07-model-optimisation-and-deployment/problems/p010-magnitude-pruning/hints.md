## Hint 1

How many entries must go? Write `k` in terms of `fraction` and the number of entries (`weights.size`), and decide how to turn it into an integer.

## Hint 2

You need the **positions** of the `k` smallest magnitudes, not the values. Which NumPy function gives the order of indices that sorts an
array, and which `kind` makes ties keep their original order? How can you index a 2-D array with flat positions?

## Hint 3

```text
out = copy of weights as float
k = int(out.size * fraction)
order = argsort(abs(out), axis=None, kind="stable")[:k]     # flat indices, smallest magnitude first
out.flat[order] = 0
sparsity = mean(weights == 0)
```
