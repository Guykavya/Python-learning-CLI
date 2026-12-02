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
