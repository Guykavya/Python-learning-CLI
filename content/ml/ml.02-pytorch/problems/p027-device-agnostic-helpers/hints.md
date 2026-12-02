## Hint 1

A nested batch is a tree: containers are branches, tensors and other values are leaves. Which function can handle a branch by calling
itself on every child?

## Hint 2

Four cases, checked with `isinstance`: tensor → `obj.to(device)`; dict → a new dict with every value converted; list → a new list;
tuple → `tuple(...)` of the converted items; anything else → `obj`. For `pick_device`, test CUDA first, then MPS, then fall back.

## Hint 3

```text
to_device(obj, d):
    tensor -> obj.to(d)
    dict   -> {k: to_device(v, d) for k, v in obj.items()}
    list   -> [to_device(v, d) for v in obj]
    tuple  -> tuple(to_device(v, d) for v in obj)
    else   -> obj
```
