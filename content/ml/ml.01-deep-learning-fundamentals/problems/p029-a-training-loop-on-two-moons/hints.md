## Hint 1

What has to change between two epochs, and what has to stay the same? (The order of the examples changes; the generator is made
once, before the loop, from `seed`.) And why must the update be `p -= ...` rather than `p = p - ...`?

## Hint 2

`range(0, N, batch)` gives the start of every slice; `order[start:start + batch]` is a slice of the permutation, and the last one is
shorter on its own.

## Hint 3

```text
rng = default_rng(seed); params = net.params(); history = []
for epoch in 1..epochs:
    order = rng.permutation(N)
    for start in range(0, N, batch):
        idx = order[start:start+batch]
        _, grads = net.loss_and_grads(X[idx], y[idx])
        for p, g in zip(params, grads): p -= lr * g
    history.append({epoch, train_loss=net.loss(X,y), val_loss=net.loss(Xv,yv), train_acc, val_acc})
return history
```
