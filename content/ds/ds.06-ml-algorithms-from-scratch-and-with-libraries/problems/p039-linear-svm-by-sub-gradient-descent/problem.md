# Linear SVM by sub-gradient descent

Chapter section 9.2. The hinge has a corner, so the objective `½‖w‖² + C Σ max(0, 1 − y(w·x + b))` has no gradient there. Use a
**sub-gradient** and two standard tricks: a shrinking step size and **averaging** the later iterates.

Write `linear_svm_subgradient(X, y, C=1.0, iters=20000)` returning `(w, b)`. `y` may be 0/1 or −1/+1: convert with `y = np.where(y > 0, 1.0, -1.0)`.

At step `t = 1, 2, …, iters`:

```text
viol = rows with y·(X w + b) < 1
g_w  = w − C · Σ_viol y_i x_i
g_b  = −C · Σ_viol y_i
step = 1 / (t + 100)
w ← w − step · g_w,     b ← b − step · g_b · 0.5
```

Average `w` and `b` over the **second half** of the steps (`t > iters // 2`) with a running mean, and return the averages.

The tests compare with `SVC(kernel="linear", C, tol=1e-8)`: your objective within 1% of its objective (measured: within 1e-6) and the same
predicted class for at least 98% of the points, on three datasets.

<details><summary>The test data</summary>

```python
def svm_data(seed):
    return make_blobs(n_samples=200, centers=[[-1.5, -1], [1.5, 1]], cluster_std=1.2, random_state=seed)
```

</details>
