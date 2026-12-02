## Hint 1

Build it bottom-up and test each piece before the next: `Linear` and `SoftmaxCrossEntropy` first (a one-layer network must pass a
gradient check), then `Tanh`/`ReLU`, then `Sequential`, then the optimisers, then `train`. Which values must each `forward` keep on
`self` so that `backward` can use them?

## Hint 2

The parameter arrays are shared: `Sequential.params()` returns the layers' own arrays, the optimiser keeps that list, and
`step` must change those arrays in place (`p -= ...`). But `grads()` must return the **latest** gradient arrays, so call it after
every `backward` (`opt.step(model.grads())`), not once at the start.

## Hint 3

```text
Linear.backward(dout):  dW = x.T @ dout; db = dout.sum(0); return dout @ W.T
ReLU.backward(dout):    return dout * (x > 0)          Tanh.backward(dout): return dout * (1 - out**2)
Sequential.backward:    for layer in reversed(layers): dout = layer.backward(dout)
loss:                   log_p = z - max - log(sum(exp(z - max))); d = exp(log_p); d[range(N), y] -= 1; return -mean(log_p[range(N), y]), d / N
train:                  rng once; per epoch: order = rng.permutation(N); per batch: loss, d = loss_fn(model.forward(Xb, True), yb)
                        model.backward(d); opt.step(model.grads()); then validation with train=False
```
