## Hint 1

`pd.Series(y).rolling(m, center=True).mean()` is the odd-`m` trend. For an even `m` you need weights, so use `.apply(lambda v: v @ w, raw=True)` on a window of
`m + 1` values. How do you take the mean of `detrended[i], detrended[i + m], …` in one slice?

## Hint 2

```text
trend: odd m  -> rolling(m, center=True).mean()
       even m -> rolling(m + 1, center=True).apply(v @ w), w = [0.5, 1, ..., 1, 0.5] / m
pattern[i] = nanmean(detrended[i::m]);  pattern -= pattern.mean()
seasonal = pattern[arange(n) % m];  remainder = y - trend - seasonal
```
