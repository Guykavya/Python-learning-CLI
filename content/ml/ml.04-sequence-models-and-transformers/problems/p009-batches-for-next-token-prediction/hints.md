## Hint 1

If a window starts at `i`, which index does the last target read? What is the largest start that keeps it inside `data`? (The
chapter's bound is one more conservative than necessary; use it exactly.)

## Hint 2

Slice once per start position and stack the slices into a `(B, T)` tensor. Pass the generator to `randint`, never use the global
random state.

## Hint 3

```text
ix = randint(0, len(data) - T - 1, (B,), generator=gen)
x = stack([data[i : i + T] for i in ix]); y = stack([data[i + 1 : i + T + 1] for i in ix])
```
