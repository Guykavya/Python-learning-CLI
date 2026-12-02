# Lloyd's k-means

Chapter section 10.1. k-means minimises the **inertia** (total squared distance from each point to its centre) by alternating two steps
until nothing changes:

1. **Assign** each point to its nearest centre (the first one on a distance tie: `np.argmin`).
2. **Update** each centre to the mean of its points (a centre with no points stays where it is).

Write `kmeans_lloyd(X, init_centres, max_iter=300)` returning `(labels, centres, inertia, n_iter)`:

- start from a float copy of `init_centres` (do not modify the caller's array);
- each iteration: assign, compute the new centres, and **stop** when the new centres are exactly equal to the old ones
  (`np.array_equal`), or after `max_iter` iterations; `n_iter` counts the iterations run;
- `labels` are the assignments of the last iteration, `inertia` the total squared distance of the points to the final centres of their labels.

The tests compare with `KMeans(n_clusters=k, init=init_centres, n_init=1, algorithm="lloyd", tol=0)`: identical labels, centres to 1e-9,
inertia to a relative 1e-10.

## Example

```text
X = [[0], [1], [10], [11]], init = [[0], [1]]
iteration 1: labels [0, 1, 1, 1], centres [[0], [7.33]]
iteration 2: labels [0, 0, 1, 1], centres [[0.5], [10.5]]
iteration 3: same centres -> stop.  inertia = 4 * 0.25 = 1.0
```
