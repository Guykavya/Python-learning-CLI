# Forward pass of a 2-layer network

Chapter sections 2.1 and 2.2. A layer computes `Z = A @ W + b`, then applies the activation. The **last** layer has no
activation: it outputs raw scores (logits).

Write `forward(X, params, act=np.tanh)`:

- `X` has shape `(N, d_in)`: one example per row (batch-first).
- `params` is a list of `(W, b)` pairs, one per layer: `W` has shape `(d_in, d_out)`, `b` has shape `(d_out,)`.
  The list can have any length (1 layer, 2 layers, 3 layers, ...).
- `act` is a function applied element-wise after every layer **except the last**.
- Return the output of the last layer, shape `(N, d_out_of_last_layer)`. Do not change `X` or the parameters.

Use NumPy only.

## Example

A 2-2-1 network with ReLU, worked by hand:

```text
X  = [[1, 2], [-1, 1]]
W1 = [[1, -1], [0.5, 1]]    b1 = [0, -0.5]
W2 = [[1], [-2]]            b2 = [0.5]
relu = lambda z: np.maximum(z, 0)

row 0: z1 = [1*1 + 2*0.5 + 0,  1*(-1) + 2*1 - 0.5] = [2, 0.5]    relu -> [2, 0.5]    out = 2*1 + 0.5*(-2) + 0.5 =  1.5
row 1: z1 = [-1 + 0.5 + 0,    1 + 1 - 0.5]       = [-0.5, 1.5] relu -> [0, 1.5]    out = 0*1 + 1.5*(-2) + 0.5 = -2.5

forward(X, [(W1, b1), (W2, b2)], relu)   ->  [[ 1.5], [-2.5]]     shape (2, 1)
```

The tests also check that a batch of 5 rows gives the same answer as 5 single rows stacked, and that a 3-layer network works.
