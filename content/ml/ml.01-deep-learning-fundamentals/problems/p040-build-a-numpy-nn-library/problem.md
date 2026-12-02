# Build: a NumPy NN library

Chapter section 13 (the project). Put the whole chapter into one small, tested library, NumPy only (no torch). Your
`solution.py` must define every name below; the tests are like the chapter's section 13.3.

## Layers

Every layer has `forward(x, train=True)`, `backward(dout)` (returns `d loss / d x` and stores the parameter gradients),
`params()` and `grads()` (lists of arrays, same order; `[]` for layers without parameters).

| Layer | Behaviour |
|---|---|
| `Linear(fan_in, fan_out, init="he", rng=None)` | `W` `(fan_in, fan_out)` from `rng.normal(0, std)`, std: `"he"` `sqrt(2/fan_in)`, `"xavier"` `sqrt(2/(fan_in+fan_out))`, `"small"` `0.01`; `b` zeros; `rng=None` means `np.random.default_rng(0)`; `params()` = `[W, b]` |
| `ReLU()`, `Tanh()` | element-wise, no parameters |
| `Dropout(p=0.5, seed=0)` | inverted dropout with its own generator; mask `(rng.random(x.shape) >= p) / (1 − p)` in training; identity in evaluation or when `p == 0` |
| `BatchNorm1d(n, momentum=0.1, eps=1e-5)` | as in problem p035: batch statistics in training (biased variance), running mean and **unbiased** running variance updated with `momentum`, running statistics in evaluation; `params()` = `[gamma, beta]` |
| `Sequential(*layers)` | `forward` / `backward` through the layers; `params()` and `grads()` concatenate the layers' lists; `predict(X)` = `forward(X, train=False).argmax(1)` |

## Loss

`SoftmaxCrossEntropy()(logits, y)` returns `(mean loss as a float, d loss / d logits)`, the gradient being
`(softmax(logits) − one_hot(y)) / N`. Use log-sum-exp with the row maximum subtracted, so logits of 1000 do not overflow.

## Optimisers

Both take the list of parameter arrays and update them **in place** in `step(grads)`. Decoupled weight decay
(`p -= lr · weight_decay · p`, after the update) applies only to arrays with `ndim ≥ 2` (weights, not biases or `gamma`/`beta`).

- `SGD(params, lr=0.01, momentum=0.0, weight_decay=0.0)`: `v = momentum · v + g`, `p -= lr · v`.
- `Adam(params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0)`: bias-corrected, `t` counts steps from 1,
  `p -= lr · m̂ / (sqrt(v̂) + eps)`.

## Training

`train(model, loss_fn, opt, X, y, epochs=20, batch_size=32, seed=0, X_val=None, y_val=None)` returns
`{"train_loss": [...], "val_loss": [...], "val_acc": [...]}`, one entry per epoch (the validation lists stay empty without `X_val`).
Each epoch: a new permutation from `np.random.default_rng(seed)` (made once), mini-batches of `batch_size`, then
`forward(train=True)` → loss → `backward` → `opt.step(model.grads())`. `train_loss` is the mean of the batch losses weighted by batch
size. Validation is measured with `forward(X_val, train=False)`.

## What the tests check

Gradient checks of every layer and of the input by finite differences (relative error < 1e-6, < 1e-5 with batch norm); the loss value
and gradient; dropout and batch norm in both modes; SGD with momentum against hand values (0.8, 0.46, 0.062 on `f(w) = w²` from 1 with
`lr = 0.1`, momentum 0.9); weight decay; Adam against a step-by-step version; initial loss ≈ ln 10; overfitting one batch of 32;
identical results for the same seed; and digits test accuracy ≥ 0.90 on three seeds (the data come from `sklearn.datasets.load_digits`,
scaled by 1/16, inside the test). The whole test file runs in a few seconds.

## Example

```text
rng = np.random.default_rng(0)
m = Sequential(Linear(64, 64, rng=rng), BatchNorm1d(64), ReLU(), Dropout(0.2), Linear(64, 10, rng=rng))
h = train(m, SoftmaxCrossEntropy(), Adam(m.params(), lr=3e-3), X_train, y_train, epochs=15, X_val=X_test, y_val=y_test)
h["val_acc"][-1]        -> about 0.98 (the reference reaches 0.97-0.99)
```
