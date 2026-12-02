## Hint 1

How can you tell whether a parameter belongs to the head? Comparing tensors with `==` compares values; which comparison asks "is it the
same object"?

## Hint 2

Collect the head's parameters in a set of ids: `head_ids = {id(p) for p in model.head.parameters()}`. Then walk `model.parameters()` once
and sort each trainable parameter into the body or the head list.

## Hint 3

```text
head_ids = {id(p) for p in model.head.parameters()}
body, head = [], []
for p in model.parameters():
    if not p.requires_grad: continue
    (head if id(p) in head_ids else body).append(p)
groups = []
if body: groups.append({"params": body, "lr": lr_body})
if head: groups.append({"params": head, "lr": lr_head})
```
