## Model answer

**1. `.item()`.** It returns a plain Python float. `torch.tensor(...)` then builds a **new leaf** with no history, so `loss` has no
`grad_fn` and `loss.backward()` raises "element 0 of tensors does not require grad and does not have a grad_fn". The graph from `w`
to `loss` was cut. Fix: stay in tensors, `loss = (w ** 2).sum()`. Use `.item()` only for logging, after the loss is computed.

**2. NumPy round trip.** NumPy does not record operations, and `.detach().numpy()` explicitly leaves the graph (PyTorch even refuses
`.numpy()` on a tensor that requires grad). The result is again a tensor with no history: `backward()` errors, or, if it is added to
another loss, `w` silently gets **no** contribution from this part. Fix: use the torch operation (`torch.square`), or write a custom
`autograd.Function` with its own backward if a NumPy routine is unavoidable.

**3a. In place on a leaf.** `w.add_(1.0)` raises at once: "a leaf Variable that requires grad is being used in an in-place operation".
Changing a parameter is an optimiser's job and must happen under `torch.no_grad()` (that is what `optimizer.step()` does).

**3b. In place on a saved value.** `exp` saves its **output** for the backward pass (the derivative of `exp` is `exp`). `b.mul_(2.0)`
overwrites it, so at `backward()` PyTorch raises "one of the variables needed for gradient computation has been modified by an inplace
operation". The version counter on the tensor detects it. Fix: `b = b * 2.0` (a new tensor).

**4. `detach` inside the model.** `h` is cut from the graph, so the loss's gradient stops at `h`: `layer2` gets gradients, **`layer1`
gets none** (its `.grad` stays `None`) and never learns. There is no error: training runs and the loss falls a little, which makes this
bug hard to see. Fix: remove `.detach()`. Check by listing which parameters have `.grad is None` after one backward (problem p037).

`detach()` is right when you want a value **without** its history: logging, a target that must be treated as a constant, an EMA or
target network, or stopping gradients into a frozen part on purpose.

**Checklist: your answer should mention**
- [ ] ★ for each of the four snippets: what happens, why in graph terms, and the fix
- [ ] `.item()` returns a Python number: the result has no `grad_fn`, the graph is cut (backward errors)
- [ ] NumPy operations are not recorded; `.detach().numpy()` leaves the graph (fix: torch operations or a custom `Function`)
- [ ] in place on a leaf that requires grad raises at once; parameters are changed only under `no_grad` (the optimiser)
- [ ] in place on a value saved for backward (`exp`'s output) raises at `backward()` (version counter); fix with an out-of-place op
- [ ] ★ `detach()` mid-model: no error, but the earlier layers get `grad is None` and never learn
- [ ] at least one legitimate use of `detach` / `no_grad`

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
