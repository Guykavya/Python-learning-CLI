## Approach

Turn every line into a small record `(is_from, module_lower, line)` and put it in one of three lists. A sort with
the key `(is_from, module_lower)` puts `import` lines (False) before `from` lines (True) and orders by module name
without case. Python's sort is stable, so lines with the same key stay in input order. Skipping lines already seen
removes exact duplicates. Finally join the non-empty groups with `""`.

## Code

```python
def sort_imports(lines, stdlib, third_party):
    groups = [[], [], []]
    seen = set()
    for line in lines:
        if not line.strip():
            continue
        tokens = line.split()
        if tokens[0] not in ("import", "from") or len(tokens) < 2:
            raise ValueError(f"not an import line: {line!r}")
        if line in seen:
            continue
        seen.add(line)
        module = tokens[1]
        top = module.split(".")[0]
        if top in stdlib:
            index = 0
        elif top in third_party:
            index = 1
        else:
            index = 2
        groups[index].append((tokens[0] == "from", module.lower(), line))
    result = []
    for group in groups:
        if not group:
            continue
        if result:
            result.append("")
        group.sort(key=lambda item: (item[0], item[1]))
        result.extend(item[2] for item in group)
    return result
```

## Complexity

O(n log n) for sorting `n` lines; the group and duplicate checks are O(1) per line.

## Another way

Compute a single sort key `(group, is_from, module_lower)` for all lines, sort once, then insert a `""` whenever the group
number changes between two neighbours. It is shorter, and it is how a real sorter is often written.
