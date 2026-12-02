# Sampling for imbalance

Chapter section 4.4. With 90% negatives, a model that always says "negative" is 90% accurate and learns nothing about the rare class.
One fix is to **oversample**: draw examples with probabilities chosen so that every class is equally likely to be drawn.
`WeightedRandomSampler(weights, num_samples, replacement=True, generator=g)` draws index `i` with probability proportional to
`weights[i]`.

Write two functions:

1. `balanced_weights(y)`: `y` a `long` tensor of class labels `0 .. C-1`. Return a float tensor of shape `(N,)` where example `i` gets
   `1 / (number of examples with label y[i])`. Then the weights of each class add up to 1, so every class present gets the same total.
2. `balanced_sampler(y, num_samples, seed)`: return a `WeightedRandomSampler` with those weights, `num_samples` draws,
   `replacement=True` and a `torch.Generator` seeded with `seed`.

## Example

```python
y = torch.tensor([0, 0, 0, 1])
balanced_weights(y).tolist()           # [0.3333, 0.3333, 0.3333, 1.0]   (each class sums to 1)

y = torch.cat([torch.zeros(900, dtype=torch.long), torch.ones(100, dtype=torch.long)])
idx = torch.tensor(list(balanced_sampler(y, 2000, seed=0)))
y[idx].float().mean()                  # about 0.5   (10% in the data, about half in the draws)
```

Why must `replacement=True`? There are only 100 positives; drawing 1,000 of them needs repeats.
