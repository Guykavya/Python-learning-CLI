## Walk-through

| line | memory involved | printed |
|---|---|---|
| `n[0] = 10.0` | `n` and `shared` are the same three numbers; `copied` was copied before the change | `[10.0, 2.0, 3.0] [1.0, 2.0, 3.0]` |
| `shared.mul_(2)` | in place on the shared memory, so `n` doubles | `[20.0, 4.0, 6.0]` |
| `back[1] = -5.0` | `copied.numpy()` shares `copied`'s memory | `[1.0, -5.0, 3.0]` |
| `f[2] = 0.0` | `.float()` made a float32 copy; `n` keeps its 6.0 | `[20.0, 4.0, 6.0] [20.0, 4.0, 0.0]` |
| dtypes | `from_numpy` keeps NumPy's float64; `.float()` is float32 | `True True` |

## The lesson

`from_numpy` and `.numpy()` are free (no copy) and therefore **linked**: an in-place change on either side shows on the other. Use
`torch.tensor(a)` (or `.clone()`) when you need independence. A dtype change always copies, which is why `f` is independent. For the
question after the program: the model sees the normalised values, even though the tensor was created before the normalisation.
