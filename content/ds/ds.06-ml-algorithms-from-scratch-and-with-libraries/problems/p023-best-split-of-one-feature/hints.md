## Hint 1

After sorting by `x`, the rows left of cut `i` are the first `i + 1` sorted rows. Their class counts are a running total, which `np.cumsum`
of a one-hot label matrix gives for every cut at once. Which cuts are not allowed?

## Hint 2

```text
order = argsort(x); xs = x[order]; Y = one-hot(y)[order]
left = cumsum(Y)[:-1]; right = total - left; nl = 1..n-1; nr = n - nl
gain = gini(total) - (nl*gini(left) + nr*gini(right)) / n
gain[xs[1:] == xs[:-1]] = -inf              # no cut inside equal values
i = argmax(gain)   ->  threshold xs[i]/2 + xs[i+1]/2
```
`np.argmax` returns the first maximum, which is the smallest threshold.
