## Hint 1

What does `nn.utils.clip_grad_norm_` return: the norm before or after clipping? In which order must clipping and `opt.step()` come,
and why?

## Hint 2

`total = nn.utils.clip_grad_norm_(model.parameters(), max_norm)` clips in place and returns the original total norm as a tensor.
Then `opt.step()`, then `return float(total)`.

## Hint 3

```text
total = clip_grad_norm_(all parameters of model, max_norm)
opt.step()
return float(total)
```
