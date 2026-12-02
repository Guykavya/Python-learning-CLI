## Hint 1

Keep a box labelled `w.grad`. Each `backward()` computes a new gradient and **adds** it to what is in the box. What is in the box at
the start, and what does `w.grad = None` do to it?

## Hint 2

Gradients: `(w * x).sum()` gives `x = [3, 0.5]`; `(w ** 2).sum()` gives `2w = [2, -4]` (w itself never changes here);
`2 * (w * x).sum()` gives `2x`. `x` was created without `requires_grad`, so autograd never fills its `.grad`.

## Hint 3

```text
box = [3, 0.5]
box = [3, 0.5] + [3, 0.5]
box = previous + [2, -4]
box = None (printed as None)
box = [6, 1]
x.grad is None -> True
```
