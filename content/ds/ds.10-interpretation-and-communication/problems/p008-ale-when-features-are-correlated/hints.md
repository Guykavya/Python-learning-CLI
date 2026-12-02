## Hint 1

Two parts. First the bins: quantile edges, and the bin number of each row with `searchsorted` (clip so the maximum falls in the last bin). Second the effect: for the rows of one bin, **replace the feature by the bin's two edges** and average the difference of predictions. Why is it important that you keep the rows' other columns as they are?

## Hint 2

```text
edges = unique(quantile(x, linspace(0, 1, n_bins+1)));  idx = clip(searchsorted(edges, x, "right") - 1, 0, len(edges) - 2)
effects[k] = mean(predict(rows_k with feature=edges[k+1]) - predict(rows_k with feature=edges[k]))
ale = [0, cumsum(effects)];  centre = sum(counts * (ale[:-1] + ale[1:]) / 2) / sum(counts);  return edges, ale - centre
```
