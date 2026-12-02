## Hint 1

Which checks look at the network **once** (no training), and which need training? Do the cheap ones first. For the ones that train,
how do you avoid changing the network the caller gave you?

## Hint 2

The update ratio is about weights: skip the bias vectors (`p.ndim == 2` keeps the matrices). A bias that starts at zero has norm 0,
and dividing by it would make every healthy network look broken.

## Hint 3

```text
rep = {}
rep.initial_loss = net.loss(X, y); rep.initial_loss_ok = |initial_loss - ln C| < 0.5
_, grads = net.loss_and_grads(X, y)
rep.grads_nonzero = all(max|g| > 1e-12 for g in grads)
rep.update_ratio = max(lr*norm(g)/max(norm(p),1e-12) for p, g if p.ndim == 2); ok if 1e-5 <= r <= 0.1
small = deepcopy(net); 1000 SGD steps on X[:20]; small_batch_loss = small.loss(...); ok if finite and < 0.1
k = int(0.7*N); full = deepcopy(net); 300 SGD steps on X[:k]; holdout_acc on X[k:]
baseline_acc = max(bincount(y[k:])) / len(y[k:]); beats_baseline = holdout_acc >= baseline_acc + 0.1
rep.problems = [names of False flags, in table order]
```
