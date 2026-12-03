## Approach

Compute the ancestors of `other` (the walk of problem p001) and ask whether `current` is among them. Because a
commit is its own ancestor, the case `current == other` comes out `True` without special code.

## Code

```python
def ancestors(graph, tip):
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


def is_fast_forward(graph, current, other):
    return current in ancestors(graph, other)
```

## Complexity

O(V + E) for the one ancestor walk.

## Another way

Stop the walk as soon as you meet `current` (return `True` inside the loop), and return `False` when the stack is
empty. On a long history where `current` is just a few commits behind `other`, that answers after a few steps.
This is what `git merge-base --is-ancestor current other` does.
