## Approach

Split the model's parameters by membership of `model.head`, using object identity (`id`), because tensors compare by value. Walking
`model.parameters()` instead of `model.features.parameters()` catches every parameter that is not in the head, whatever the model calls
it. Frozen parameters are skipped: an optimiser should not even hold them (it would waste memory on their moment estimates with Adam).

## Code

```python
def param_groups(model, lr_body, lr_head):
    head_ids = {id(p) for p in model.head.parameters()}
    body, head = [], []
    for p in model.parameters():
        if not p.requires_grad:
            continue
        (head if id(p) in head_ids else body).append(p)
    groups = []
    if body:
        groups.append({"params": body, "lr": lr_body})
    if head:
        groups.append({"params": head, "lr": lr_head})
    return groups
```

## Complexity

O(P) for P parameter tensors.

## Another way

Name-based: `for name, p in model.named_parameters(): (head if name.startswith("head.") else body).append(p)`. Readable, but it breaks
when a layer is shared or the head has another name. Real fine-tuning recipes often use more than two groups (a smaller rate for each
earlier stage, "layer-wise learning-rate decay") built the same way.
