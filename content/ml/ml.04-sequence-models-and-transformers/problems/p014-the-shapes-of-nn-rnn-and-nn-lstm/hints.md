## Hint 1

Write the input shape as `(B, T, D) = (4, 7, 5)` and the hidden size `H = 3`. `out` keeps `B` and `T`; what is its last axis with one
direction, and with two? `h_n` has one entry per (layer, direction).

## Hint 2

The second layer of a bidirectional stack reads the concatenated output of the first, so its input size is `2H`, not `D`. Without
`batch_first=True` PyTorch reads the input as `(T, B, D)`: the same tensor now means 4 time steps of a batch of 7.

## Hint 3

```text
out: (B, T, H * directions)          h_n, c_n: (layers * directions, B, H)
LSTM weight_ih_lk: (4H, input size of layer k)      parameters of one LSTM layer: 4H (D + H) + 2 * 4H
```
