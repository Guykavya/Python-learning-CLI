## Approach

The greedy CART recursion, written so that every small decision is the one scikit-learn makes: float32 inputs, midpoint thresholds, the
`1e-7` rule for distinct values, `min_samples_leaf` on both children, and "first best wins" over features in index order. On data where
the best split of every node is unique, those rules force the same tree; where two splits tie, scikit-learn's random feature order may pick
the other one (problem p026, chapter section 6.5).

## Code

See `reference.py` of this problem: `_best_split` (vectorised search per feature with cumulative class counts), `_grow` (recursive, pre-order
node list), `predict_proba` (walk from the root), `splits` (pre-order fingerprint).

## Cost

Each level of the tree sorts every feature in every node: about `O(d · n log n)` per level, `O(depth · d · n log n)` in total.

## Another way

Store the tree in arrays (`feature`, `threshold`, `left`, `right`, `value`) as scikit-learn's `tree_` does; prediction can then be
vectorised level by level instead of walking row by row in Python.
