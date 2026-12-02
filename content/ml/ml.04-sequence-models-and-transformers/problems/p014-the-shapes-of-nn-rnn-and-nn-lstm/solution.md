## Walk-through

| line | why |
|---|---|
| `rnn (4, 7, 3) (2, 4, 3)` | `out` is `(B, T, H)`; `h_n` has one state per layer: 2 |
| `bi-rnn (4, 7, 6) (4, 4, 3)` | forward and backward outputs are concatenated: `2H = 6`; `h_n` has 2 layers × 2 directions = 4 |
| `bi-lstm (4, 7, 6) (4, 4, 3) (4, 4, 3)` | the same for the LSTM; `c_n` has the same shape as `h_n` |
| `weight_ih_l0 (12, 5) \| weight_ih_l1 (12, 6)` | four gates: `4H = 12` rows; layer 1 reads `D = 5`, layer 2 reads `2H = 6` |
| `lstm, batch_first=False (4, 7, 3) (1, 7, 3)` | the tensor is read as `(T, B, D) = (4, 7, 5)`: 7 sequences of 4 steps |
| `parameters ...: 120` | `4·3·5 + 4·3·3 + 2·4·3 = 60 + 36 + 24` |

## The lesson

The `batch_first=False` line runs **without an error** and silently treats the batch as time. Shape mistakes in recurrent code rarely
crash; they quietly compute something else. Print the shapes (or assert them) at every step until they are second nature.
