# A NumPy `Tensor` with matmul

Chapter section 7.4. `solution.py` holds the chapter's array autograd: `unbroadcast`, `log_softmax`, and a `Tensor` with `+`, `*` and
`backward()` already working. Add the four operations a neural network needs:

| method | forward | backward (accumulate with `+=`) |
|---|---|---|
| `a @ b` | `a.data @ b.data` | `a.grad += out.grad @ b.dataᵀ`, `b.grad += a.dataᵀ @ out.grad` |
| `t.relu()` | `max(t, 0)` entry by entry | `t.grad += (t.data > 0) · out.grad` |
| `t.sum()` | the sum of all entries, shape `()` | every entry gets `out.grad` |
| `t.cross_entropy(y)` | mean of `−log_softmax(t)[i, y[i]]` over the `N` rows | `t.grad += (softmax(t) − one_hot(y)) / N · out.grad` |

`cross_entropy` is **fused**: it takes the raw logits and does softmax and the loss in one node, with the short gradient of chapter
section 4.3. Use the given `log_softmax` so logits of 1000 do not overflow (`softmax = exp(log_softmax)`).

Each method returns a new `Tensor` whose `_prev` holds its inputs, like `__add__` does.

**What the test checks.** It builds a ReLU network out of your Tensors and compares the loss and every gradient with a hand-written
`MLP` backward pass (the one from p020, embedded in the test) on the same weights, to `1e-10`. It also checks `(A @ B) @ C` summed,
a weight used twice, and `relu` and `cross_entropy` on their own.

## Example

```text
X = Tensor(x, requires_grad=False)           # x has shape (6, 5)
W1, b1, W2, b2 = Tensor(...), ...             # shapes (5, 4), (4,), (4, 3), (3,)
loss = ((X @ W1 + b1).relu() @ W2 + b2).cross_entropy(y)
loss.backward()
W1.grad, b1.grad, ...   ->  equal to MLP.backward's dW0, db0, ... on the same weights
Tensor([[1000., 0.], [0., 1000.]]).cross_entropy(np.array([0, 0])).data  ->  500.0
```
