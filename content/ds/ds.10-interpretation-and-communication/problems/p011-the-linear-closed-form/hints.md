## Hint 1

If the model is a sum of one term per feature, what happens to a feature's marginal contribution when the other features are present or absent? So what is the whole Shapley average equal to?

## Hint 2

```text
phi = w * (x - background_mean)     # element by element
```
