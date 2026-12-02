## Hint 1

What shape does `X @ W1` have when `X` is `(N, d_in)` and `W1` is `(d_in, d_out)`? How does NumPy add a bias of shape `(d_out,)` to it?

## Hint 2

You need to know, inside the loop, whether the current layer is the last one. `enumerate(params)` gives the index; the last index is
`len(params) - 1`.

## Hint 3

```text
A = X
for i, (W, b) in enumerate(params):
    Z = A @ W + b
    if i is not the last index: A = act(Z)
    else: A = Z
return A
```
