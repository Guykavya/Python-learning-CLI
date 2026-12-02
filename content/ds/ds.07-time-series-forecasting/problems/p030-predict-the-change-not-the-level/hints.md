## Hint 1

Build the table with arrays, not loops over rows: origins as a column `(n_origins, 1)`, steps as a row `(1, h)`, so `T = origins + steps` is a 2-D table of target positions. Which positions of `ly` do `T − 7J` and `T − 7(J + 1)` select, and why are they already known at the origin?

## Hint 2

```text
ly = log(y_train) + h NaNs at the end;  dates = history + future dates
origins 35..n-2, ks 1..h:  T = o + k;  J = ceil(k/7);  lvl[o] = mean(ly[o-27:o+1])
X = [ly[T - 7J] - lvl, ly[T - 7(J+1)] - lvl, k, weekday(T)];  target = ly[T] - lvl;  keep rows where target is finite
fit HGB;  forecast = exp(lvl[n-1] + model.predict(features at origin n-1))
```
