## Approach

One loop runs the chain rule from the output back to the input. At layer `i`, the arriving gradient `dZ` gives the two parameter
gradients directly (`dW = A[i]ᵀ dZ` because `Z = A W`; `db = Σ dZ` because the bias is broadcast over the rows), and then it is pushed
through the weights (`dZ Wᵀ`) and through the previous layer's activation (`⊙ act'(Z[i−1])`). Collecting `(db, dW)` while walking
backwards and reversing at the end gives the order of `params()`.

## Code

```python
def backward(self, dlogits):
    df = ACTS[self.act][1]
    grads = []
    dZ = dlogits
    for i in reversed(range(len(self.W))):
        grads += [dZ.sum(0), self.A[i].T @ dZ]
        if i > 0:
            dZ = (dZ @ self.W[i].T) * df(self.Z[i - 1])
    grads.reverse()
    return grads
```

## Cost

About two matrix products per layer, the same order of work as the forward pass, whatever the number of parameters. Memory: the
`A` and `Z` lists saved by `forward`.

## Another way

Fill two lists `dWs[i]` and `dbs[i]` by index while walking backwards and interleave them at the end; no reversal needed. Or make
`backward` also return `dX = dZ @ W[0].T` (chapter 6.9, "Try it"), the gradient with respect to the input.
