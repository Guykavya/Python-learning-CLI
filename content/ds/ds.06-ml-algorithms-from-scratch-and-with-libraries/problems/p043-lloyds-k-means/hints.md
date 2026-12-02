## Hint 1

With the squared distances from every point to every centre (an `(n, k)` table), which NumPy call gives each point's nearest centre? Then:
how do you get the mean of the points of cluster `k`, and what if there are none?

## Hint 2

```text
C = float copy of init
for n_iter in 1..max_iter:
    labels = argmin(sq_dist(X, C), axis=1)
    new_C = [X[labels == k].mean(0) if any else C[k] for k]
    if array_equal(new_C, C): break
    C = new_C
inertia = ((X - C[labels])**2).sum()
```
