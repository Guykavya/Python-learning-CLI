## Hint 1

Start at the last layer. `Z[L−1] = A[L−1] @ W[L−1] + b[L−1]`, and you know `dZ` for it (it is `dlogits`). For a product `A @ W`,
which shapes must `dW` and the gradient passed back to `A` have? Let the shapes tell you where the transposes go.

## Hint 2

The bias was added to every row, so its gradient is the **sum** over rows (`dlogits` already contains the `1/N`). Passing back through
a hidden activation multiplies element by element by its derivative **at the pre-activation** `Z`, not at `A`.

## Hint 3

```text
df = derivative of the activation
grads = []
dZ = dlogits
for i from L-1 down to 0:
    grads += [dZ.sum(0), A[i].T @ dZ]          # db, dW (reversed order for now)
    if i > 0:
        dZ = (dZ @ W[i].T) * df(Z[i-1])
reverse grads  ->  [dW0, db0, dW1, db1, ...]
```
