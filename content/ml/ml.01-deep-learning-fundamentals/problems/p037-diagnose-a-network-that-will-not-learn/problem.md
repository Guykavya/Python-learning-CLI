# Diagnose a network that will not learn

Chapter section 12.1. A network that trains badly rarely crashes: it just learns nothing. The cure is a fixed set of cheap checks,
run before long training. Write them as one function that returns a report.

Write `diagnose(net, X, y, lr, n_classes=2)` (NumPy, `math`, `copy`) that returns a dict with these keys:

| Check | Value keys | Flag (True = healthy) |
|---|---|---|
| 1. Initial loss | `"initial_loss"` = `net.loss(X, y)` before any training | `"initial_loss_ok"`: `abs(initial_loss − ln(n_classes)) < 0.5` |
| 2. Gradients | (none) | `"grads_nonzero"`: from `net.loss_and_grads(X, y)`, **every** gradient array has `max(abs(g)) > 1e-12` |
| 3. Update size | `"update_ratio"` = largest `lr · norm(g) / max(norm(W), 1e-12)` over the **weight matrices** (`p.ndim == 2`) | `"update_ratio_ok"`: `1e-5 ≤ update_ratio ≤ 0.1` |
| 4. Overfit 20 examples | `"small_batch_loss"` = loss on `X[:20], y[:20]` after **1000** full-batch SGD steps on them | `"overfits_small_batch"`: the loss is finite and `< 0.1` |
| 5. Generalise | `"holdout_acc"`: train on the first `k = int(0.7·N)` rows with **300** full-batch SGD steps, accuracy on the rest; `"baseline_acc"` = share of the most frequent class in `y[k:]` | `"beats_baseline"`: `holdout_acc ≥ baseline_acc + 0.1` |

Plus `"problems"`: the names of the flags that are False, in the order of the table.

"Full-batch SGD step" means: `_, grads = net.loss_and_grads(Xs, ys)`, then `p -= lr * g` for every parameter. Checks 4 and 5 train
**copies** of the network (`copy.deepcopy(net)`); the caller's network must be unchanged. A run that diverges produces `inf`/`nan`
and NumPy warnings; wrap the training in `with np.errstate(all="ignore"):`. A NaN loss is not `< 0.1`.

## The network you receive

The same interface as in problem p029: `net.params()` (`[W0, b0, W1, b1, ...]`), `net.loss_and_grads(X, y)`, `net.loss(X, y)`,
`net.predict(X)`. The data are two classes in 2-D: an inner circle and an outer ring, which no straight line separates.

## Example

The tests break a healthy network (tanh, 2-32-32-2, `lr = 0.3`) in five ways. Each must raise the right flag:

```text
healthy                         -> problems == []
lr = 10                         -> "update_ratio_ok" in problems      (ratio about 0.3 to 1.2)
labels shuffled                 -> "beats_baseline" in problems, but the first three checks pass
all weights zero (ReLU)         -> "grads_nonzero" in problems
no non-linearity (identity)     -> "overfits_small_batch" in problems, gradients and ratio fine
last layer weights × 100        -> "initial_loss_ok" in problems
```
