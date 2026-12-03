## Approach

Work on tuples of three integers. Each comma-separated part becomes a check. Operators are plain comparisons.
A caret or tilde (or a bare version) gives a half-open range `low <= version < upper`, where `upper` is the lower
bound with one position bumped by 1 and everything after it set to 0.

## Code

```python
def _numbers(text):
    return [int(p) for p in text.split(".")]


def _pad(numbers):
    return tuple(numbers + [0] * (3 - len(numbers)))


def _bump(given, index):
    head = given[:index] + [given[index] + 1]
    return tuple(head + [0] * (3 - len(head)))


def _part_matches(part, version):
    if part == "*":
        return True
    for op in (">=", "<=", ">", "<", "="):
        if part.startswith(op):
            bound = _pad(_numbers(part[len(op):].strip()))
            return {
                ">=": version >= bound, "<=": version <= bound, ">": version > bound,
                "<": version < bound, "=": version == bound,
            }[op]
    if part.startswith("~"):
        given = _numbers(part[1:].strip())
        index = 0 if len(given) == 1 else 1
    else:
        given = _numbers(part[1:].strip() if part.startswith("^") else part)
        index = len(given) - 1
        for i, n in enumerate(given):
            if n != 0:
                index = i
                break
    return _pad(given) <= version < _bump(given, index)


def matches(req, version):
    v = tuple(int(p) for p in version.split("."))
    return all(_part_matches(part.strip(), v) for part in req.split(","))
```

## Complexity

O(p) for p parts; each part does a handful of tuple operations.

## Another way

Rewrite every part into plain `(op, bound)` pairs first (a caret becomes `>=low` and `<upper`), then the check
is one `all(...)` over simple comparisons. That is how real semver libraries work, and it makes the printing of a
"same as" form (the third column of the table) easy.
