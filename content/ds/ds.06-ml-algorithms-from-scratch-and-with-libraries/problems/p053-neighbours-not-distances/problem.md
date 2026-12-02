# Neighbours, not distances

Chapter sections 12.3 and 12.4. t-SNE keeps **neighbourhoods** and throws away global distances. Measure both on data whose true geometry you know.

Write three functions:

1. `knn_indices(Z, k)`: for every row of `Z`, the indices of its `k` nearest **other** rows (exclude the row itself), shape `(n, k)`.
2. `neighbour_preservation(X, Y, k)`: the mean over all points of `|kNN_X(i) ∩ kNN_Y(i)| / k`: the share of each point's `k` nearest
   neighbours in the original space `X` that are still among its `k` nearest neighbours in the embedding `Y`. 1 = all kept.
3. `gap_ratio(Y, groups)`: with the centroid of each group, `dist(A, B) / dist(A, C)` for the groups labelled `"A"`, `"B"`, `"C"`.

The tests build the chapter's three clusters (A tight and B loose are close; C is ten times further: true ratio 0.10), run
`TSNE(perplexity=30, max_iter=500, init="pca", random_state=0)` on 300 points, and check that t-SNE keeps far more neighbours than a random
2-D layout, while its gap ratio is **not** the true one. (Measured while writing this problem: 0.44 of the 10 nearest neighbours kept,
0.03 for a random layout; t-SNE gap ratio 0.21 against the true 0.10.)

<details><summary>The data</summary>

```python
def three_clusters(n_per=100, seed=0):
    """Chapter 12.3: A tight (spread 0.5) and B loose (spread 3) are close; C is ten times further away."""
    r = np.random.default_rng(seed)
    dim = 10
    centre = {"A": np.zeros(dim), "B": np.r_[5.0, np.zeros(dim - 1)], "C": np.r_[50.0, np.zeros(dim - 1)]}
    spread = {"A": 0.5, "B": 3.0, "C": 1.0}
    X = np.vstack([centre[g] + r.normal(0, spread[g], (n_per, dim)) for g in "ABC"])
    return X, np.repeat(list("ABC"), n_per)
```

</details>
