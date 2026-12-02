## Approach

Each operation only needs its local backward rule; `backward()` and `unbroadcast` (given) handle the order and the broadcast bias.
The matrix-product rule follows from the shapes (and from `∂(AB)_ij/∂A_ik = B_kj`). ReLU lets the gradient pass where its input
was positive. `sum` spreads its single gradient to every entry. The fused cross-entropy skips the softmax Jacobian entirely: the
gradient with respect to the logits is `(p − one_hot)/N`. With these four, the Tensor network computes exactly what the hand-written
backward pass of p020 computes, because both are the same chain rule.

## Code

```python
def __matmul__(self, o):
    out = Tensor(self.data @ o.data, (self, o))
    def _b():
        self.grad += out.grad @ o.data.T
        o.grad += self.data.T @ out.grad
    out._backward = _b
    return out

def relu(self):
    out = Tensor(np.maximum(self.data, 0), (self,))
    def _b():
        self.grad += (self.data > 0) * out.grad
    out._backward = _b
    return out

def sum(self):
    out = Tensor(self.data.sum(), (self,))
    def _b():
        self.grad += np.ones_like(self.data) * out.grad
    out._backward = _b
    return out

def cross_entropy(self, y):
    ls = log_softmax(self.data)
    n = len(y)
    out = Tensor(-np.mean(ls[np.arange(n), y]), (self,))
    def _b():
        self.grad += (np.exp(ls) - np.eye(self.data.shape[1])[y]) / n * out.grad
    out._backward = _b
    return out
```

## Cost

The backward of `@` is two matrix products, the same size as the forward one: so the whole backward pass costs about twice the forward
pass, as chapter section 6.8 promised.

## Another way

Build the cross-entropy from smaller pieces (`exp`, `sum` over an axis, `log`, indexing). It works but needs more operations, more memory
and is less stable; the fused version is what PyTorch's `F.cross_entropy` does.
