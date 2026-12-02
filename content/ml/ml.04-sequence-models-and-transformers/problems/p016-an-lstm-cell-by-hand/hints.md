## Hint 1

Start from the RNN loop of problem 13. What changes? There are now two states to carry, and the single matrix product gives `4H`
numbers per example instead of `H`. How do you cut a `(B, 4H)` tensor into four `(B, H)` pieces?

## Hint 2

`gates.chunk(4, dim=1)` returns the four pieces **in order**, and PyTorch's order is `i, f, g, o`. Three of them go through a sigmoid,
one through tanh: which one, and why must it be able to be negative?

## Hint 3

```text
h, c = zeros (or state)
for t: gates = x[:, t] @ w_ih.T + b_ih + h @ w_hh.T + b_hh
       i, f, g, o = chunk(gates, 4); i, f, o = sigmoid(...); g = tanh(g)
       c = f * c + i * g; h = o * tanh(c); collect h
return stack(outs, 1), (h, c)
```
