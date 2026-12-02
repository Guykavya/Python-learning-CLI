## Hint 1

`build` appends a node only **after** it has built all of its `_prev`, in tuple order. Start with `build(e)`: `e._prev` is `(s, a)`, so
it goes into `s` first. Where does `a` first get appended, and what happens when `build` meets `a` again later?

## Hint 2

The loop calls `v._backward()` **before** printing, but `_backward` changes the grads of `v`'s inputs, not `v.grad` itself. So
"its grad" is the gradient `v` had when it was visited. Only `e` and `ab` touch `a.grad`: `e` adds `s.data · e.grad`, and `ab` adds
`b.data · ab.grad`.

## Hint 3

```text
order (inputs first): a, b, ab, c, s, e        reversed: e, s, c, ab, b, a
e: s.grad += a.data*1 = 2;  a.grad += s.data*1 = 4
s: ab.grad += 2;  c.grad += 2
ab: a.grad += b.data*2;  b.grad += a.data*2
```
