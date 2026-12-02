## Hint 1

Three small pieces. The bootstrap recipe is fully specified: draw an index matrix, take the row means, take two quantiles. The sign test only needs the number of questions that changed and the binomial tail. For the paired difference, what must you do with ids that appear in only one run?

## Hint 2

```text
means = v[rng.integers(0, len(v), size=(n_boot, len(v)))].mean(axis=1);  (np.quantile(means, lo), np.quantile(means, 1 - lo))
p = sum(math.comb(n, i) for i in range(k + 1)) / 2**n;  min(1.0, 2p)
ids = sorted(set(new) & set(base));  d = [new[i] - base[i]];  unmatched = sorted(set(new) ^ set(base))
```
