# Choose an ARIMA order by AIC

Chapter section 8.4. The **AIC** trades fit against complexity (lower is better) and can compare models fitted to the **same data with the same differencing**. Write `best_order(y, candidates)` that
returns `(best, aics)`:

- `candidates` is a list of `(p, d, q)` tuples, all with the same `d`;
- for each one fit `statsmodels.tsa.arima.model.ARIMA(y, order=order, trend="n").fit()` and read its `.aic`;
- `aics` is a dict `{order: aic}` (floats) and `best` is the order with the **lowest** AIC (on an exact tie, the first in the list).

Raise `ValueError` if `candidates` is empty or mixes different `d`.

The tests simulate an **AR(2)** process, `y_t = 0.6 y_{t−1} − 0.5 y_{t−2} + ε_t`, 500 values, for three seeds, and require `p = 2` among the candidates
`(0,0,0), (1,0,0), (2,0,0), (3,0,0), (0,0,1)`.

## Example

```text
best_order(ar2_series, [(0,0,0), (1,0,0), (2,0,0), (3,0,0)])   ->   ((2, 0, 0), {(0,0,0): 1429.2, (1,0,0): 1170.6, (2,0,0): 1138.3, (3,0,0): 1140.2})     (numbers of one simulated series)
```
