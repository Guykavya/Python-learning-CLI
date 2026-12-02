## Hint 1

`model.named_modules()` yields `(full_name, module)` for every module; `module.named_children()` yields `(short_name, child)` for its
direct children. Which of the two gives you the parent you need for `setattr`?

## Hint 2

Freeze first, then wrap: `LoRALinear` creates new parameters `A` and `B` that are trainable; freezing after wrapping would freeze them
too. The head is unfrozen last.

## Hint 3

```text
for p in model.parameters(): p.requires_grad = False
for _, mod in list(model.named_modules()):
    for child_name, child in list(mod.named_children()):
        if child_name in targets and isinstance(child, nn.Linear): setattr(mod, child_name, LoRALinear(child, r, alpha, dropout))
for p in model.classifier.parameters(): p.requires_grad = True
```
