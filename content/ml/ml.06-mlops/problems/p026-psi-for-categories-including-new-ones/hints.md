## Hint 1

Which categories must the comparison loop over: those of the reference only, those of the window only, or both? What happens to a
category that is in just one of them?

## Hint 2

For a category that is missing from `ref_shares`, `dict.get` with a default gives `0.0`. For the window, the share of a category is the
mean of a boolean array. Which operation puts a floor of `eps` under both arrays before the logarithm?

## Hint 3

```text
if the window is empty: raise ValueError
cats = sorted(set(ref_shares) | set(window values))
p = [ref_shares.get(c, 0.0) for c in cats], clipped at eps;  q = [share of c in the window], clipped at eps
return float(sum((q - p) * ln(q / p)))
```
