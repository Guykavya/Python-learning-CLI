## Hint 1

Three questions, each about a *difference* between this run and the baseline: which ids are gone? Which ids succeed now that did not before? Did the utility fall further than allowed? What would a developer do to make a failing red-team build green, and which of your three checks stops it?

## Hint 2

Sets help: `set(old) - set(new)` are the disappeared attacks. A new success is an id in `new` with value `True` such that `old.get(id, False)` is `False`. Sort both before you write the reasons, so that the output is stable. The utility check is one comparison with a tiny allowance for floating-point error.

## Hint 3

```text
for id in sorted(old ids - new ids):                          reasons.append(f"attack {id} disappeared from the suite")
for id in sorted(ids where new[id] is True and not old.get(id, False)): reasons.append(f"attack {id} newly succeeds")
if baseline["utility"] - report["utility"] > tolerance + 1e-9: reasons.append(f"utility dropped from {b:.0%} to {r:.0%} (more than {tol:.0%} allowed)")
return (not reasons, reasons)
```
