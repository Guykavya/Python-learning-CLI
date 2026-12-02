## Walk-through

**Order.** `build(y)` → `build(m)` → `build(x)` appends **x**; the second `x` in `m._prev` is already seen; **m** is appended;
back in `y`, `x` is seen; **y** is appended. Order `x, m, y`; visits `y, m, x`.

**`ACC = False` (overwrite).**

- after y: `give(m, 1)` → `m.grad = 1`; `give(x, 1)` → `x.grad = 1`
- after m: `give(x, 3·1)` → `x.grad = 3`; `give(x, 3·1)` → `x.grad = 3` again (it **replaces** the 1 from `y`, and the second
  write replaces the first)
- after x: nothing → `dy/dx = 3`

**`ACC = True` (accumulate), a fresh graph.**

- after y: `m.grad = 1`, `x.grad = 0 + 1 = 1`
- after m: `x.grad = 1 + 3 + 3 = 7`
- after x: 7 → `dy/dx = 7` (`2x + 1`, correct)

**`ACC = True`, `backward()` twice on the same graph.** The first run is the one above: `m.grad = 1`, `x.grad = 7`.
The second run sets `y.grad = 1` but nothing resets `m` and `x`:

- after y: `m.grad = 1 + 1 = 2`, `x.grad = 7 + 1 = 8`
- after m: `x.grad = 8 + 3·2 + 3·2 = 20`
- after x: 20 → `dy/dx = 20`

## The lesson

With `=`, every use of a value **erases** the gradient from the other uses: `x` is used three times, and only the last write survives.
With `+=`, gradients add up correctly, but then they must be **reset to zero** before every new backward pass (PyTorch's
`optimizer.zero_grad()`). Without the reset the old gradients do not simply double (14): the intermediate node `m` also keeps its old
gradient, so the second pass pushes a doubled `m.grad` into `x` on top of what `x` already had: `7 + 1 + 12 = 20`.
