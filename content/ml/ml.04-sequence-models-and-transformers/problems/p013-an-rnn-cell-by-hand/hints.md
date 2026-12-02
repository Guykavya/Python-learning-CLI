## Hint 1

Write the shapes of one step: `x[:, t]` is `(B, D)`, `h` is `(B, H)`. Which transposes make `x_t @ W_ih^T` and `h @ W_hh^T` both
`(B, H)`? Where do the biases broadcast?

## Hint 2

The loop over `t` is unavoidable: step `t` needs `h` from step `t - 1`. Collect each `h` in a list and stack them along `dim=1` at the
end. The last element of that list is `h_last`.

## Hint 3

```text
h = x.new_zeros(B, H) if h0 is None else h0
for t in range(T): h = tanh(x[:, t] @ w_ih.T + b_ih + h @ w_hh.T + b_hh); outs.append(h)
return stack(outs, dim=1), h
```
