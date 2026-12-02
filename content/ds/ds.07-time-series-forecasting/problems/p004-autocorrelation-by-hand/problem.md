# Autocorrelation by hand

Chapter section 3.1. The **autocorrelation at lag `k`** says how much a series resembles itself shifted by `k` steps. Write `acf(y, nlags)` returning an array of
`nlags + 1` values, where entry `k` is

```text
acf[k] = Σ_{t=k}^{n−1} (y_t − ȳ)(y_{t−k} − ȳ)  /  Σ_{t=0}^{n−1} (y_t − ȳ)²
```

with `ȳ` the mean of the **whole** series. So `acf[0]` is always 1. (The denominator does not depend on `k`; this is the convention of
`statsmodels.tsa.stattools.acf`.)

The tests compare with `statsmodels` to 1e-10 and check that a weekly series has its biggest autocorrelation at lag 7.

## Example

```text
y = [1, 2, 3, 4]      ȳ = 2.5      Σ (y − ȳ)² = 5
acf[1] = ((−0.5)(−1.5) + (0.5)(−0.5) + (1.5)(0.5)) / 5 = 1.25 / 5 = 0.25
```
