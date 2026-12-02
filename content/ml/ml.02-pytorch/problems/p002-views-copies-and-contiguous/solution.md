## Walk-through

| line | what happens | printed |
|---|---|---|
| `v[0, 1] = 10` | `v` is a view; `v[0, 1]` is memory cell 1, which is `t[0, 1]` | `[[0, 10, 2], [3, 4, 5]]` |
| `c.add_(100)` | `c` is a clone with its own cells | `[0, 10, 2] [100, 110, 102]` |
| `tt = t.t()` | a view that reads column by column; strides `(1, 3)` | `[[0, 3], [10, 4], [2, 5]] False` |
| `r = tt.reshape(6)` | no stride pattern can read `tt` in order, so `reshape` copies | `[-1, 3, 10, 4, 2, 5]` |
| `t[0, 0]` | the copy did not touch `t` | `0` |
| `s.add_(1)` | `t` is contiguous, so `reshape(3, 2)` is a view; `+1` reaches `t` | `[[1, 11, 3], [4, 5, 6]]` |
| last line | `t` is contiguous; `.contiguous()` makes a fresh row-major copy of `tt` | `True True` |

## The lesson

Ask of every operation: "new memory or the same memory?" `view`, slicing, `t()`, `permute` and (when possible) `reshape` share
memory; `clone`, `contiguous` on a non-contiguous tensor and `reshape` when it must, copy. A write through a view, or an in-place `_`
method, changes every tensor that shares those cells. `tt.view(6)` raises an error, because `view` never copies.
If `r` came from `tt.contiguous().view(6)` nothing would change in the output: it is also a copy.
