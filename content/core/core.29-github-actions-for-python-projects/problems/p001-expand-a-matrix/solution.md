## Approach

Do the three steps of the rule in order. `itertools.product(*lists)` gives the combinations with the last list changing
fastest, which is the product order of the statement; `zip(axes, values)` attaches the axis names. Exclusion filters the
list with "any entry matches", where "matches" is "all keys of the entry equal". Inclusion walks the entries; for each one
it updates every matching combination and appends a copy of the entry only when nothing matched. Because the combinations
are fresh dicts, and the appended entries are copies, the arguments are never changed.

## Code

```python
from itertools import product


def expand_matrix(matrix, include=(), exclude=()):
    axes = dict(matrix)
    combos = [dict(zip(axes, values)) for values in product(*axes.values())]
    combos = [c for c in combos
              if not any(all(c.get(k) == v for k, v in e.items()) for e in exclude)]
    for entry in include:
        matched = False
        for combo in combos:
            if all(combo[k] == v for k, v in entry.items() if k in axes):
                combo.update(entry)
                matched = True
        if not matched:
            combos.append(dict(entry))
    return combos
```

## Complexity

The product has the multiplication of the axis lengths (n) combinations. Exclusion costs O(n x e x k) for e entries of
k keys, inclusion O(n x i x k). A matrix is small (GitHub caps it), so the cost does not matter; the **number of jobs**
matters, because each one costs minutes (chapter section 7.3).

## Another way

A recursive version builds the combinations axis by axis (`for value in first axis: for rest in expand(rest axes)`) and
gives the same order. Real GitHub has more details (for example, an `include` entry that would overwrite an original
axis value creates a new combination instead of changing one); this model keeps the rule of the chapter.
