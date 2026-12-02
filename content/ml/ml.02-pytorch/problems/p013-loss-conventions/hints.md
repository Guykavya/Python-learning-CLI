## Hint 1

For each task write down, before any code, the shape and dtype the loss function expects for both arguments (the table in section 3.4
helps). What does PyTorch do when the shapes are `(5, 1)` and `(5,)`?

## Hint 2

Check first, compute second. `logits.dim()`, `target.dim()`, `target.shape != logits.shape` and `target.is_floating_point()` give all
the checks. Convert with `target.long()` for cross-entropy and `target.to(logits.dtype)` for the other two.

## Hint 3

```text
if task == multiclass:
    check logits 2-D, target 1-D with N entries, target not float -> else ValueError
    return cross_entropy(logits, target.long())
if task in (binary, regression):
    if shapes differ: raise ValueError(naming both shapes)
    return bce_with_logits(...) or mse(...) with target.to(logits.dtype)
raise ValueError(unknown task)
```
