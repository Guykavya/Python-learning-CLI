## Hint 1

The metric is "the mean of a True/False array". What does `make_scorer` need to know about the direction of the metric?

## Hint 2

```text
within_10pct: float(np.mean(np.abs(pred - true) <= 0.10 * np.abs(true)))
make_scorer(within_10pct, greater_is_better=True)
```
