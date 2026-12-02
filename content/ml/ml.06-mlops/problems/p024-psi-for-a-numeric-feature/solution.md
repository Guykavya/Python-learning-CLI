## Approach

PSI is a sum over bins of a product of two things that always have the same sign: if the current share is higher than the reference
share, both `(q - p)` and `ln(q / p)` are positive; if lower, both are negative. So every term is non-negative and the total is `0` only
when the shares agree. The `ln` is the reason for the `eps` floor: a bin that is empty in one of the samples would give `ln(0)`; with
the floor the term is large but finite, and it says "this bin appeared or vanished". The bin edges come from the reference (its
deciles), so each reference bin holds about 10% of the data and a shift shows as the current shares moving away from 10%.

## Code

```python
def psi_numeric(ref, cur, edges, eps=1e-4):
    p = np.clip(np.histogram(ref, edges)[0] / len(ref), eps, None)
    q = np.clip(np.histogram(cur, edges)[0] / len(cur), eps, None)
    return float(np.sum((q - p) * np.log(q / p)))
```

## Complexity

`O((n + m) log b)` for `n` and `m` values and `b` bins.

## Another way

Use `scipy.stats.entropy` (a KL divergence) twice: PSI equals `KL(q || p) + KL(p || q)`. A KS test compares the whole cumulative
distributions instead of binned shares (the chapter shows why its p-value alone is a bad alarm on big windows).
