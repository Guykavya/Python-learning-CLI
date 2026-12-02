## Approach

A gate is a set of **written-down promises**: how much of each quality metric you may lose, the floors you never cross, the ceilings on cost and latency, and the trade-offs you accepted on purpose and in public (they stay visible as warnings). Refusing to compare runs from different datasets is the first rule: a changed question set changes every number.

## Code

```python
def gate(base, new, rules):
    if base["dataset_hash"] != new["dataset_hash"]:
        raise ValueError("the two runs used different datasets: their numbers are not comparable")
    accepted = set(rules.get("accepted", []))
    failures, warnings = [], []

    def value(run, m):
        if m not in run["metrics"]:
            raise ValueError(f"metric {m!r} is missing from a run")
        return run["metrics"][m]

    def report(m, message):
        (warnings if m in accepted else failures).append(("accepted trade-off: " if m in accepted else "") + message)

    for m, allowed in rules.get("max_drop", {}).items():
        b, n = value(base, m), value(new, m)
        if b - n > allowed + 1e-9:
            report(m, f"{m} dropped by {b - n:.3f} (limit {allowed:.3f}): {b:.3f} -> {n:.3f}")
    for m, minimum in rules.get("min_level", {}).items():
        n = value(new, m)
        if n < minimum:
            report(m, f"{m} = {n:.3f} is below the minimum {minimum:.3f}")
    for m, ceiling in rules.get("max_value", {}).items():
        n = value(new, m)
        if n > ceiling:
            report(m, f"{m} = {n:.3f} is above the ceiling {ceiling:.3f}")
    return {"passed": not failures, "failures": failures, "warnings": warnings}
```

## Cost

`O(metrics)`.

## Another way

The chapter's gate uses statistical comparisons per case (sign test and bootstrap, problem p021) instead of raw drops, so a 0.03 drop on 44 cases only fails when it is provably real; the version here is the threshold form that most teams start with. The CLI of p025 combines both.
