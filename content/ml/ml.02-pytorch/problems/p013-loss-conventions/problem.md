# Loss conventions

Chapter section 3.4. Each loss has its own convention for inputs and targets, and some mistakes give **no error**: an MSE between an
`(N, 1)` prediction and an `(N,)` target broadcasts to an `(N, N)` matrix and returns a wrong number (bug 9 of section 10).

Write `loss_for(task, logits, target)` that picks the right loss, converts the target, and **refuses** shapes that would broadcast:

| `task` | `logits` | `target` | loss |
|---|---|---|---|
| `"multiclass"` | `(N, C)` raw scores | `(N,)` integer class indices (any integer dtype) | `F.cross_entropy`, target converted to `long` |
| `"binary"` | raw scores, any shape | 0/1 values (int, bool or float), **same shape** | `F.binary_cross_entropy_with_logits`, target converted to float |
| `"regression"` | predictions, any shape | numbers, **same shape** | `F.mse_loss`, target converted to the logits' dtype |

Raise `ValueError` (with a message that names both shapes) when:

- `"multiclass"`: `logits` is not 2-D, `target` is not 1-D of length `N`, or `target` is a floating-point tensor;
- `"binary"` / `"regression"`: `target.shape != logits.shape` (do **not** squeeze or broadcast for the caller);
- `task` is anything else.

Return the mean loss (a 0-dim tensor that keeps the graph, so `.backward()` works). Never apply softmax or sigmoid yourself.

## Example

```python
logits = torch.tensor([[2.0, 0.0, 0.0], [0.0, 0.0, 0.0]])
loss_for("multiclass", logits, torch.tensor([0, 2], dtype=torch.int32))   # tensor(0.6691)   ((0.2395 + 1.0986) / 2)
loss_for("binary", torch.zeros(4), torch.tensor([1, 0, 1, 0]))            # tensor(0.6931)   (ln 2)
loss_for("regression", torch.zeros(5, 1), torch.zeros(5))                 # ValueError: ... (5, 1) ... (5,) ...
```
