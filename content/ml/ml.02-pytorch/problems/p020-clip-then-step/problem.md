# Clip, then step

Chapter section 5.3. One bad batch can produce a huge gradient and one huge step can wreck a model. **Clipping by global norm**
rescales all gradients together so that `sqrt(sum of every gradient element squared)` is at most `max_norm`; their direction is kept.
It goes after `backward()` and before `optimizer.step()`.

Write `clip_and_step(model, opt, max_norm)`. The gradients are already in the parameters' `.grad` (the caller ran `backward()`).

- Clip all of `model`'s gradients to global norm `max_norm` (`nn.utils.clip_grad_norm_`).
- Then call `opt.step()`.
- Return the global norm **before** clipping, as a Python float (useful to log: a spike shows a bad batch).
- When the norm is already at most `max_norm`, the gradients are left unchanged.

## Example

```python
p = nn.Parameter(torch.tensor([3.0, 4.0]))
model = nn.Module(); model.p = p
(p * torch.tensor([300.0, 400.0])).sum().backward()     # grad [300, 400], norm 500
opt = torch.optim.SGD([p], lr=1.0)
clip_and_step(model, opt, max_norm=1.0)                 # 500.0
p.grad.tolist()                                         # [0.6, 0.8]   (norm 1)
p.tolist()                                              # [2.4, 3.2]   (3 - 0.6, 4 - 0.8)
```
