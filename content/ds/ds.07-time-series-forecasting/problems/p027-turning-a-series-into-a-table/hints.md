## Hint 1

`y.shift(j)` moves the values down by `j` rows: row `t` then holds `y[t − j]`. What happens to the first `j` rows? For a rolling mean of the **past**, which function must be applied before `rolling`?

## Hint 2

```text
X = DataFrame({"lag{j}": y.shift(j) for j in lags})
for w in rolls: X["roll{w}"] = y.shift(1).rolling(w).mean()
X = X.dropna();  return X, y.loc[X.index]
```
