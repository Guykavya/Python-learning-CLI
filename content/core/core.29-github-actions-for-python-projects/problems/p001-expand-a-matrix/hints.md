## Hint 1

Think of three passes over a list of combinations. Which standard-library tool turns several lists into all their
combinations, and how do you turn each tuple it gives back into a dict that knows the axis names? For the exclude
pass: what must be true, key by key, for an entry to "match" a combination? For the include pass: why must the
comparison skip keys that are not axes, and what do you do when no combination matched?

## Hint 2

```
axes = dict(matrix)
combos = [dict(zip(axes, values)) for values in product(*axes.values())]
combos = [c for c in combos if not any(all(c.get(k) == v for k, v in e.items()) for e in exclude)]
for entry in include:
    matched = False
    for combo in combos:
        if all(combo[k] == v for k, v in entry.items() if k in axes):
            combo.update(entry); matched = True
    if not matched: combos.append(dict(entry))
return combos
```
