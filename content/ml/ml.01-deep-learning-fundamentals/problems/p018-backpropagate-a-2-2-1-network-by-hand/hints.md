## Hint 1

Do the forward pass first and keep every number: you need `a1` twice in the backward pass. With `z1 = [0.5, 0.1]`, what are `a1`,
`z2 = a1[0]·W2[0] + a1[1]·W2[1] + b2` and `loss = ½ (z2 − 1)²`?

## Hint 2

Everything in the backward pass is `dz2 = z2 − y` times something. `dW2[j] = a1[j]·dz2`, `db2 = dz2`, `da1[j] = dz2·W2[j]`.
Then through tanh: `dz1[j] = da1[j]·(1 − a1[j]²)`.

## Hint 3

```text
dW1[i, j] = x[i] * dz1[j]          # row i = input i, column j = hidden unit j
row 0 (x[0] = 1.0):  dz1[0], dz1[1]
row 1 (x[1] = 0.5):  half of each
db1 = dz1 (one example, so the sum over the batch is the row itself)
```

Round each printed value to 4 places only at the end; check the sign of every number.
