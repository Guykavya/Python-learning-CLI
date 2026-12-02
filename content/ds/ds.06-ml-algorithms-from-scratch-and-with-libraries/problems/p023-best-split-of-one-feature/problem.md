# Best split of one feature

Chapter section 6.3. For one numeric feature `x` and class labels `y`, find the best threshold the way a CART tree does.

Write `best_split(x, y)` returning `(threshold, gain)`:

- Candidate thresholds are the **midpoints** between neighbouring **distinct** sorted values: `v[i] / 2 + v[i + 1] / 2`.
- A row goes left if `x <= threshold`.
- `gain = gini(parent) − (n_L · gini(left) + n_R · gini(right)) / n`.
- Return the threshold with the **largest** gain; on a tie, the **smallest** threshold. If `x` has only one distinct value, return `(None, 0.0)`.

Aim for one sort and cumulative class counts rather than recounting each side for every threshold (the tests use 2,000 rows), but a clear
loop over the candidates is acceptable as a first version.

## Example

```text
x = [1, 2, 3, 4], y = [0, 0, 1, 1]   ->   (2.5, 0.5)       parent Gini 0.5, both children pure
x = [5, 5, 5],    y = [0, 1, 0]      ->   (None, 0.0)
```
