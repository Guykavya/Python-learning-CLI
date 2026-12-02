## Approach

Exactly the classification tree with "class counts" replaced by "sum of y and sum of y²". The same four rules make the structure match
scikit-learn's.

## Code

See `reference.py` of this problem: `_best_split` computes all variance gains of a feature from running sums, `_grow` recurses in
pre-order, `predict` walks each row to its leaf mean.

## Cost

As for the classification tree: about `O(depth · d · n log n)`.

## Another way

The gain can also be written as `n_L · n_R / n² · (mean_L − mean_R)²` (the "Friedman" form that gradient boosting used to name separately).
It is algebraically the same as the variance reduction, so it chooses the same splits.
