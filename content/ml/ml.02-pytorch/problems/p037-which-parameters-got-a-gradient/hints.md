## Hint 1

Draw the graph from the loss backwards. Which path goes through `l3`, and where does it stop? Which path goes through `skip`? Is there
any path from the loss to `l1` or `l2` that does not pass through the `.detach()`?

## Hint 2

`l1` and `l2` are only reachable through the detached `h`: no gradient. `l3.weight` and both `skip` parameters are reached.
`l3.bias` is reached by the graph but has `requires_grad=False`, so it gets none. Count elements: `l3.weight` is `3 × 8`, `skip.weight`
`3 × 4`, `skip.bias` 3.

## Hint 3

```text
name          requires_grad   grad is None
l1.*          True            True
l2.*          True            True
l3.weight     True            False
l3.bias       False           True
skip.*        True            False
count = 24 + 12 + 3 = 39
after zero_grad(): every grad is None -> True
```
