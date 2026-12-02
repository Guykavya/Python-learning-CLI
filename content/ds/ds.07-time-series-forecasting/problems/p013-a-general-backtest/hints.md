## Hint 1

Write the loop over origins first (your `origins` of p012). Inside it, which slice is the training data, which the covariates for the future, and where do the five columns of each row come from (`o − 1` and `o + k`)?

## Hint 2

```text
for o in range(initial, len(y) - h + 1, step):
    lo = 0 or max(0, o - window)
    fc = forecaster(y.iloc[lo:o], h, X_tr=X.iloc[lo:o], X_future=X.iloc[o:o+h])
    check len(fc) == h
    for k in 0..h-1: row = (y.index[o-1], y.index[o+k], k+1, y.iloc[o+k], fc[k])
```
