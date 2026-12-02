## Hint 1

`df` is "in how many rows is this column non-zero": `(X > 0).sum(axis=0)`. Scaling every column of a sparse matrix by a vector is `X.multiply(idf)`; scaling every row is a product with a diagonal matrix `sparse.diags(1 / norms) @ X`. Where do the data of the sparse matrix live, and how do you apply `1 + ln(c)` to the non-zero entries only?

## Hint 2

```text
X = float copy;  N = rows;  df = (X > 0).sum(0)
idf = log((1+N)/(1+df)) + 1   or   log(N/df) + 1
if sublinear: X.data = 1 + log(X.data)
X = X.multiply(idf);  norms = sqrt(row sums of squares), 0 -> 1;  T = diags(1/norms) @ X
```
