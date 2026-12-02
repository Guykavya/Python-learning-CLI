## Hint 1

Copy the pattern of `__mul__`: compute the output array, make `out = Tensor(array, (inputs...))`, define `_b()`, attach it, return
`out`. For `@`, use the shape rule: `a.grad` must have the shape of `a` `(n, k)`, and `out.grad` is `(n, m)`. Which product of
`out.grad` with `b.data` (shape `(k, m)`) gives `(n, k)`?

## Hint 2

`sum()` turns many numbers into one, so its backward copies one number back to every entry: `np.ones_like(self.data) * out.grad`.
For `cross_entropy`, save `ls = log_softmax(self.data)` in the closure; then `softmax = np.exp(ls)` and the one-hot rows are
`np.eye(C)[y]`.

## Hint 3

```text
__matmul__:     out = Tensor(a @ b, (self, o));        back: self.grad += out.grad @ o.data.T;  o.grad += self.data.T @ out.grad
relu:           out = Tensor(max(x, 0), (self,));      back: self.grad += (self.data > 0) * out.grad
sum:            out = Tensor(x.sum(), (self,));        back: self.grad += ones_like(x) * out.grad
cross_entropy:  ls = log_softmax(x); n = len(y)
                out = Tensor(-mean(ls[arange(n), y]), (self,))
                back: self.grad += (exp(ls) - eye(C)[y]) / n * out.grad
```
