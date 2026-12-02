## Hint 1

After step 1 you have two arrays with one number per origin. A bootstrap sample is a list of origin positions drawn with replacement; the **same** list is used for both arrays. Why the same list?

## Hint 2

```text
em, eb = mean abs error per origin (Series indexed by origin); same index or ValueError
idx = rng.integers(0, n, (n_boot, n))
boots = 1 - em[idx].mean(axis=1) / eb[idx].mean(axis=1)          # one skill per resample
return point, percentile(boots, 2.5), percentile(boots, 97.5)
```
