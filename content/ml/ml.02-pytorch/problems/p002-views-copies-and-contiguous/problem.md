# Views, copies and contiguous

Chapter sections 1.3 and 1.6. A **view** shares memory with its parent, so a write through one shows in the other. `clone()` makes a
true copy. `t()` (transpose) is a view whose elements are no longer stored row by row, so it is **not contiguous**; `reshape` of a
non-contiguous tensor has to **copy**, while `reshape` of a contiguous one returns a view. Methods ending in `_` change a tensor in place.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch

t = torch.arange(6).reshape(2, 3)
v = t.view(3, 2)
v[0, 1] = 10
print(t.tolist())

c = t.clone()
c.add_(100)
print(t[0].tolist(), c[0].tolist())

tt = t.t()
print(tt.tolist(), tt.is_contiguous())

r = tt.reshape(6)
r[0] = -1
print(r.tolist())
print(t[0, 0].item())

s = t.reshape(3, 2)
s.add_(1)
print(t.tolist())
print(t.is_contiguous(), tt.contiguous().is_contiguous())
```

`.tolist()` prints nested Python lists, `.item()` a plain number, and `True`/`False` print as words.

## Example

For `a = torch.arange(4).reshape(2, 2); a.view(4)[3] = 9; print(a.tolist())` the line is `[[0, 1], [2, 9]]`: the view and `a` share
the same four memory cells.

## After you answer

- Why can `tt.view(6)` not work at all, while `tt.reshape(6)` can?
- Which line would change if `r = tt.reshape(6)` were replaced by `r = tt.contiguous().view(6)`?
