# Never loop over examples

Chapter section 8.2. A forward pass on one row costs almost as much as on hundreds of rows: the fixed overhead of each call dominates.
The chapter measured 300 single-row predictions as about 64 times slower than one batch of 300.

Write `batch_predict(model, X, batch_size=4096)`:

- `X` is a float tensor `(N, d)`. Return a `long` tensor `(N,)` with the predicted class (`argmax` of the logits) for every row.
- Put the model in eval mode and record no graph.
- Process the rows in **chunks** of `batch_size` (the last chunk may be smaller), so a huge `X` never needs all activations at once:
  `ceil(N / batch_size)` forward calls, never one call per row.

## Example

```python
model = nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10))
pred = batch_predict(model, torch.randn(10_000, 64))
pred.shape, pred.dtype            # (torch.Size([10000]), torch.int64)
# 3 forward calls for 10,000 rows with batch_size=4096 (4096 + 4096 + 1808)
```

The test checks the predictions against row-by-row predictions, counts the forward calls, and compares your time with a row-by-row loop
measured in the same test (you must be at least 5 times faster; a vectorised version is usually more than 50 times faster).
