## Hint 1

`model(X)` already works on all the rows of `X` at once. What is left to do is to split `X` into slices of at most `batch_size` rows.
Which `range` gives the start of each slice?

## Hint 2

`range(0, len(X), batch_size)` gives `0, 4096, 8192, ...`; `X[i:i + batch_size]` is safe at the end (slicing stops at `N`). Collect
`model(chunk).argmax(1)` for each chunk and `torch.cat` the results, inside `model.eval()` and `torch.no_grad()`.

## Hint 3

```text
model.eval()
with no_grad:
    return cat([model(X[i:i + bs]).argmax(1) for i in range(0, N, bs)])
```
