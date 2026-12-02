## Hint 1

What does `"  a \t b ".split()` return? And `" ".join(...)` of that?

## Hint 2

Normalise the training texts once, into a set. Then go through `other_texts`.

## Hint 3

```text
seen = {_norm(t) for t in train_texts}
count = sum(_norm(t) in seen for t in other_texts)
leaked = sorted({_norm(t) for t in other_texts} & seen)
```
