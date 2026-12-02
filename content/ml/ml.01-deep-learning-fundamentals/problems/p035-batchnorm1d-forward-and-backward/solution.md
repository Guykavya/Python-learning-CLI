## Approach

Forward is the chapter's formula, with one branch per mode. The running statistics follow PyTorch: exponential moving averages, and
the unbiased variance for the running estimate (normalising inside the batch uses the biased one). Backward uses the compact form:
it is what you get from writing the chain rule through `μ` and `σ²` and simplifying.

## Code

```python
import numpy as np


class BatchNorm1d:
    def __init__(self, n, momentum=0.1, eps=1e-5):
        self.gamma, self.beta = np.ones(n), np.zeros(n)
        self.dgamma, self.dbeta = np.zeros(n), np.zeros(n)
        self.running_mean, self.running_var = np.zeros(n), np.ones(n)
        self.momentum, self.eps = momentum, eps

    def forward(self, x, train=True):
        if train:
            n = len(x)
            if n < 2:
                raise ValueError("batch norm needs at least 2 examples per batch in training mode")
            mu, var = x.mean(0), x.var(0)
            self.inv_std = 1 / np.sqrt(var + self.eps)
            self.xhat = (x - mu) * self.inv_std
            self.running_mean = (1 - self.momentum) * self.running_mean + self.momentum * mu
            self.running_var = (1 - self.momentum) * self.running_var + self.momentum * var * n / (n - 1)
        else:
            self.xhat = (x - self.running_mean) / np.sqrt(self.running_var + self.eps)
        return self.gamma * self.xhat + self.beta

    def backward(self, dout):
        n = len(dout)
        self.dgamma = (dout * self.xhat).sum(0)
        self.dbeta = dout.sum(0)
        dxhat = dout * self.gamma
        return self.inv_std / n * (n * dxhat - dxhat.sum(0) - self.xhat * (dxhat * self.xhat).sum(0))

    def params(self):
        return [self.gamma, self.beta]

    def grads(self):
        return [self.dgamma, self.dbeta]
```

## Where the backward formula comes from

`x̂ᵢ = (xᵢ − μ)·s` with `s = (σ² + eps)^(−1/2)`. A change in `xᵢ` reaches the loss three ways: directly through `x̂ᵢ` (gives `N·dx̂ᵢ`),
through `μ`, which every `x̂` uses (gives `−Σ dx̂`), and through `σ²` (gives `−x̂ᵢ Σ dx̂·x̂`). The common factor `s/N` collects the rest.
A useful check: `Σ_batch dx = 0` in every column, because adding the same constant to a whole column changes nothing after
normalisation.

## Cost

`O(N·n)` for forward and backward.

## Another way

Write the backward in small steps (`dvar`, then `dmu`, then `dx`), following the graph of the computation. It is longer but easier
to derive; the finite-difference test accepts both, since they are the same function.
