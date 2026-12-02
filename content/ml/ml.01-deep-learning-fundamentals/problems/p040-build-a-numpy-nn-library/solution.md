## Approach

The design of PyTorch's `nn.Module` in miniature (chapter sections 10.1 and 13.2): every layer knows its own forward and backward
pass and owns its parameters and gradients. A `Sequential` chains them; the optimiser only sees two parallel lists, parameters and
gradients; the training loop knows nothing about layers. Each part can then be tested alone. The order to build and test it in is the
order of the test file: loss, layers by gradient check, train/eval behaviour, optimisers against hand values and a slow version, and
finally the whole-system properties (initial loss, overfit one batch, seed, accuracy).

## Code

The reference `solution.py` (about 230 lines) follows chapter section 13.2, with `train` in place of `fit`. The key pieces:

```python
class Linear:
    def __init__(self, fan_in, fan_out, init="he", rng=None):
        rng = rng if rng is not None else np.random.default_rng(0)
        std = {"he": math.sqrt(2 / fan_in), "xavier": math.sqrt(2 / (fan_in + fan_out)), "small": 0.01}[init]
        self.W, self.b = rng.normal(0, std, (fan_in, fan_out)), np.zeros(fan_out)
        self.dW, self.db = np.zeros_like(self.W), np.zeros_like(self.b)

    def forward(self, x, train=True):
        self.x = x
        return x @ self.W + self.b

    def backward(self, dout):
        self.dW, self.db = self.x.T @ dout, dout.sum(0)
        return dout @ self.W.T

    def params(self):
        return [self.W, self.b]

    def grads(self):
        return [self.dW, self.db]


class SoftmaxCrossEntropy:
    def __call__(self, logits, y):
        n = len(y)
        m = logits.max(axis=1, keepdims=True)
        log_p = logits - m - np.log(np.exp(logits - m).sum(axis=1, keepdims=True))
        d = np.exp(log_p)
        d[np.arange(n), y] -= 1
        return float(-np.mean(log_p[np.arange(n), y])), d / n


class Adam:
    def __init__(self, params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0):
        self.params, self.lr, self.eps, self.wd = params, lr, eps, weight_decay
        self.b1, self.b2, self.t = betas[0], betas[1], 0
        self.m = [np.zeros_like(p) for p in params]
        self.v = [np.zeros_like(p) for p in params]

    def step(self, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(self.params, grads)):
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * g ** 2
            m_hat = self.m[i] / (1 - self.b1 ** self.t)
            v_hat = self.v[i] / (1 - self.b2 ** self.t)
            p -= self.lr * m_hat / (np.sqrt(v_hat) + self.eps)
            if self.wd and p.ndim >= 2:
                p -= self.lr * self.wd * p


def train(model, loss_fn, opt, X, y, epochs=20, batch_size=32, seed=0, X_val=None, y_val=None):
    rng = np.random.default_rng(seed)
    history = {"train_loss": [], "val_loss": [], "val_acc": []}
    for _ in range(epochs):
        order = rng.permutation(len(y))
        total = 0.0
        for start in range(0, len(y), batch_size):
            idx = order[start:start + batch_size]
            loss, dlogits = loss_fn(model.forward(X[idx], train=True), y[idx])
            model.backward(dlogits)
            opt.step(model.grads())
            total += loss * len(idx)
        history["train_loss"].append(total / len(y))
        if X_val is not None:
            out = model.forward(X_val, train=False)
            history["val_loss"].append(loss_fn(out, y_val)[0])
            history["val_acc"].append(float(np.mean(out.argmax(1) == y_val)))
    return history
```

`ReLU`, `Tanh` and `Sequential` are a few lines each; `Dropout` is problem p033 and `BatchNorm1d` problem p035; `SGD` is the momentum
update of problem p013 with the same weight-decay lines as `Adam`.

## Cost

A 64-64-10 network with batch norm trains on 1,400 digits for 15 epochs in under a second on one CPU thread. The gradient checks cost
two forward passes per parameter entry, which is why they use a 6-8-3 network.

## Another way

The chapter's `nnlib` (section 13.2) puts the shared optimiser logic in an `Optimizer` base class (`step` loops, subclasses provide
`_update`), adds RMSProp, Nesterov, more losses, a schedule, early stopping and save/load (problem p039). The tests accept any design
with the same names and behaviour.
