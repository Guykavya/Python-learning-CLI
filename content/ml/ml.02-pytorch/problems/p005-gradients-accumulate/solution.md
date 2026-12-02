## Walk-through

| step | new gradient | `w.grad` after |
|---|---|---|
| `(w * x).sum()` | `x = [3.0, 0.5]` | `[3.0, 0.5]` |
| same again | `[3.0, 0.5]` | `[6.0, 1.0]` |
| `(w ** 2).sum()` | `2w = [2.0, -4.0]` | `[8.0, -3.0]` |
| `w.grad = None` | | `None` (printed as the word `None`) |
| `2 * (w * x).sum()` | `2x = [6.0, 1.0]` | `[6.0, 1.0]` |

`x` is not a leaf that requires a gradient, so `x.grad is None` prints `True`.

## The lesson

`.grad` is an accumulator. This is useful for gradient accumulation (section 6.3), and it is the commonest training bug when you
forget to clear it: each step then uses the sum of all previous gradients, which grows and grows. `w.grad = None` plays the role of
`optimizer.zero_grad()` (whose default is `set_to_none=True`).
