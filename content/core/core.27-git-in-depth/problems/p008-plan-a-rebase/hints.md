## Hint 1

Three small steps. Which **set** of commits is on the branch but not on `onto`? (Two ancestor sets.) Which patch
ids does `onto` **already** contain? (Look at all ancestors of `onto`, not only `onto` itself.) Then the **order**:
start at the tip and step to `graph[commit][0]` while the commit is in your set.

## Hint 2

```
to_replay = ancestors(branch_tip) - ancestors(onto)
already = {patch[c] for c in ancestors(onto)}
order = []
commit = branch_tip
while commit in to_replay:
    order.append(commit)
    commit = graph[commit][0]
order.reverse()
return [c for c in order if patch[c] not in already]
```
