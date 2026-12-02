# ALE when features are correlated

Chapter section 5.3. Partial dependence sets a feature to values that may be **impossible** for the row (a young borrower with a very high income). If the model behaves strangely off the data, the curve shows that strange behaviour. **Accumulated local effects (ALE)** only ask the model about **small steps inside the data**: cut the feature into quantile bins, and in each bin measure how much the prediction changes when the feature moves from the bin's lower to its upper edge **for the rows that are in that bin**; add the changes up from the left and centre the curve.

Write `ale_1d(model, X, feature, n_bins=10, predict=...)` returning `(edges, ale)`:

1. `x = X[feature]`; `edges = np.unique(np.quantile(x, np.linspace(0, 1, n_bins + 1)))`; so there are `len(edges) − 1` bins (fewer if quantiles repeat).
2. Bin of each row: `idx = np.clip(np.searchsorted(edges, x, side="right") − 1, 0, len(edges) − 2)` (the maximum value belongs to the last bin).
3. For each bin `k` with rows: **local effect** `effects[k]` = the mean over the bin's rows of `predict(model, rows with feature = edges[k+1]) − predict(model, rows with feature = edges[k])`; an empty bin has effect 0.
4. `ale = np.r_[0, np.cumsum(effects)]` (one value per edge).
5. Centre it: `centre = Σ_k counts[k] · (ale[k] + ale[k+1]) / 2 / Σ counts` and return `edges, ale − centre`.

`predict` is a function `predict(model, DataFrame) -> 1-D array`; its default is `lambda m, d: m.predict_proba(d)[:, 1]`. The tests also pass a plain Python function as the "model".

## Example

```text
a = [0, 1, 2, 3], f = a², n_bins = 2:  edges [0, 1.5, 3]
local effects  2.25 (bin 0: rows a=0 and 1, f(1.5) − f(0))  and  6.75 (bin 1: f(3) − f(1.5))
ale before centring [0, 2.25, 9];  centre 3.375;  result [−3.375, −1.125, 5.625]
```
