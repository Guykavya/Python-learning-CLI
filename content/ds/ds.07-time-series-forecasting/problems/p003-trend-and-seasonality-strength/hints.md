## Hint 1

`seasonal_decompose` leaves `NaN` at both ends of the trend and so of the remainder. If you leave them in, what does `np.var` return?

## Hint 2

```text
strength(C, R): total = var(C + R); 0.0 if total == 0 else max(0, 1 - var(R)/total)
seasonal_strength: dec = seasonal_decompose(y, "additive", period=m); keep rows where dec.resid is not NaN
                   return strength(dec.seasonal[ok], dec.resid[ok])
```
