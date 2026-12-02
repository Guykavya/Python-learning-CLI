## Hint 1

What exactly is a "context" for `n = 3`? Write the pairs `(context, next)` of `[0, 1, 2, 0]` by hand: there are two of them. Which data
structure counts tuples easily?

## Hint 2

Use tuples as dictionary keys: `context + (next,)` for the joint count, `context` alone for the context count. A `Counter` returns 0
for a key it has never seen, which is precisely the fallback rule.

## Hint 3

```text
c = n - 1
for i in c .. len(train)-1: ctx = tuple(train[i-c:i]); joint[ctx + (train[i],)] += 1; context[ctx] += 1
loss = mean over i in c .. len(val)-1 of -log((joint[...] + k) / (context[ctx] + k * V))
```
