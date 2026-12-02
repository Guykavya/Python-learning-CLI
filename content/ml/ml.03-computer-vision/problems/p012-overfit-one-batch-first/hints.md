## Hint 1

Which five lines make one training step? Which value do you have to keep after the loop, and why must it be converted with `.item()`
rather than returned as a tensor?

## Hint 2

`[p for p in model.parameters() if p.requires_grad]` is the list for the optimiser (Adam would skip frozen ones anyway, because their
`.grad` stays `None`, but being explicit is clearer). Keep the last loss in a variable that the loop overwrites.

## Hint 3

```text
model.train()
opt = Adam(trainable parameters, lr)
repeat steps times:
    loss = cross_entropy(model(xb), yb)
    opt.zero_grad(); loss.backward(); opt.step()
return loss.item()
```
