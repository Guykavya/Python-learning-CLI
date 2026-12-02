# Pairwise squared distances, vectorised

Chapter section 4.2. k-NN, k-means and DBSCAN all need the distance from every row of `A` to every row of `B`. Two Python loops over
1,000 × 1,000 rows take seconds; one matrix product takes milliseconds.

Write `pairwise_sq_dist(A, B)` returning the `(len(A), len(B))` matrix of **squared** Euclidean distances, using

```text
‖a − b‖² = ‖a‖² − 2 a·b + ‖b‖²
```

- `‖a‖²` for every row is `(A ** 2).sum(1)`; arrange it as a column `[:, None]` and `‖b‖²` as a row `[None, :]`, and broadcasting builds the table.
- Rounding can make a true 0 come out as `-1e-15`. Clip the result at 0 so that a square root never sees a negative number.
- No Python loop over rows.

The tests compare with `scipy.spatial.distance.cdist(A, B) ** 2` and time a 1,000 × 1,000 case (it must take well under a second).

## Example

```text
A = [[0, 0], [3, 4]],  B = [[0, 0]]   ->   [[0.], [25.]]
```
