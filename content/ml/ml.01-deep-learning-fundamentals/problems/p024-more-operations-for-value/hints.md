## Hint 1

Each new unary operation has the same shape as `__mul__`: compute the number, make `out = Value(number, (self,), "name")`, define a
`_backward` that does `self.grad += local_derivative * out.grad`, attach it, return `out`. Which numbers does each local derivative need,
and can you save them in the closure (as the chapter does with `t` and `e`)?

## Hint 2

`a - b` is `a + (-b)`, and `-b` is `b * -1`. `a / b` is `a * b ** -1`. When Python sees `2 - v`, it first tries `int.__sub__`, which
does not know `Value`, and then calls `v.__rsub__(2)`: the number arrives as `other`, and the result must be `other − self`.

## Hint 3

```text
__pow__(k):   out = Value(x**k);   back: self.grad += k * x**(k-1) * out.grad
tanh():       t = tanh(x);         back: self.grad += (1 - t*t) * out.grad
exp():        e = exp(x);          back: self.grad += e * out.grad
log():        back: self.grad += out.grad / x
relu():       back: self.grad += (out.data > 0) * out.grad
__neg__: self * -1     __sub__: self + (-other)     __rsub__: other + (-self)
__radd__: self + other     __rmul__: self * other
__truediv__: self * other**-1 (wrap a number first)     __rtruediv__: Value(other) * self**-1
```
