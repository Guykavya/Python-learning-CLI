## Hint 1

Turn counts into shares first. For entropy, what is `0 · log₂ 0` supposed to be, and what does NumPy compute for it?

## Hint 2

```text
c = float array; if empty, negative or total 0: raise ValueError
p = c / c.sum()
gini = 1 - sum(p**2)
entropy = -sum(p[p > 0] * log2(p[p > 0]))
```
