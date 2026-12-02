## Hint 1

`torch.bincount(y)` counts how many examples each class has. How do you turn "one number per class" into "one number per example"?
(Indexing a tensor with a tensor of indices picks one entry per index.)

## Hint 2

`counts = torch.bincount(y).float()`; then `1.0 / counts` is one weight per class, and `(1.0 / counts)[y]` is one weight per example.

## Hint 3

```text
counts = bincount(y) as float
weights = (1 / counts)[y]
sampler = WeightedRandomSampler(weights, num_samples, replacement=True, generator=seeded Generator)
```
