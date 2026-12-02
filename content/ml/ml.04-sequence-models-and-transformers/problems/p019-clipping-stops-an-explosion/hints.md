## Hint 1

Write the usual training loop first (problem 12). Where exactly must the clipping go: before `backward` there is no gradient yet, and
after `step` the damage is done.

## Hint 2

`clip_grad_norm_` treats all parameters' gradients as one long vector, computes its norm, and rescales every gradient in place by
`clip / norm` when the norm is larger. With SGD, how far can the parameters then move in one step at most?

## Hint 3

```text
opt = SGD(model.parameters(), lr)
repeat steps: logits = model(x); loss = cross_entropy(logits.reshape(-1, V), y.reshape(-1))
              opt.zero_grad(); loss.backward()
              if clip is not None: clip_grad_norm_(model.parameters(), clip)
              opt.step(); losses.append(loss.item())
```
