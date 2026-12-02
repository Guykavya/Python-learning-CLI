## Hint 1

`.training` is a flag on every module. Which modules does `model.eval()` reach? Which does `model.head.train()` reach? Does
`torch.no_grad()` change any flag?

## Hint 2

The modules are: `model`, `body`, `body[0]`, `body[1]`, `body[2]`, `head`, `head[0]`, `head[1]`. Count them for the last line.
With the head's dropout active again, the two forward passes differ.

## Hint 3

```text
start: all True
eval(): all False -> outputs equal
head.train(): head, head[0], head[1] True; model and body still False -> head dropout random -> not equal
no_grad: flags unchanged; y has no graph
train(): all 8 True
```
