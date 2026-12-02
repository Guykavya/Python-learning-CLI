## Hint 1

Broadcasting copies; the backward of a copy is a sum. NumPy broadcasts in two ways: it adds missing axes on the **left**, and it
stretches axes of size **1**. How can you tell from `grad.ndim` and `len(shape)` how many axes were added?

## Hint 2

Remove the added axes first (sum over axis 0 while `grad` has too many dimensions). Now `grad` and `shape` have the same number of axes.
Walk over them: where `shape` has a 1 but `grad` does not, sum that axis with `keepdims=True` so it stays as size 1.

## Hint 3

```text
while grad.ndim > len(shape):
    grad = grad.sum(axis=0)
for ax, n in enumerate(shape):
    if n == 1 and grad.shape[ax] != 1:
        grad = grad.sum(axis=ax, keepdims=True)
return grad
```
