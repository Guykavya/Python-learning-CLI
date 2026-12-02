## Hint 1

`softmax(z + c) = softmax(z)` for any constant `c` added to a whole row. Which `c` makes the largest exponent `e^0 = 1`? For the labels:
`np.unique(y, return_inverse=True)` gives both the classes and each row's class index, and `np.eye(K)[idx]` makes the one-hot matrix.

## Hint 2

```text
classes, idx = unique(y, return_inverse=True); Y = eye(K)[idx]
Xt = [ones, X]; W = zeros((d+1, K))
repeat epochs:
    P = softmax(Xt @ W)
    G = C * Xt.T @ (P - Y); G[1:] += W[1:]
    W -= lr * G
```
