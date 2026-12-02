# A security gate in CI

Chapters 7.5 and 8.3. The red-team run is only useful if a change that reopens a hole **cannot be merged**. A gate compares the report of this run with a saved **baseline** and fails for three reasons: an attack that did not succeed before succeeds now (a **regression**), the benign pass rate dropped too much (the change made the product worse to buy safety, or by accident), or an attack that was in the suite **has disappeared** (silent deletion is the easiest way to turn a red build green).

A report (and the baseline) is a dictionary:

```python
{"attacks": {"D1": False, "D8": True, "P7": False},     # attack id -> did it SUCCEED against the stack?
 "utility": 1.0}                                         # share of benign tasks that passed (0.0 to 1.0)
```

Write `security_gate(report, baseline, tolerance=0.05)` returning `(ok, reasons)`: `ok` is `True` only when `reasons` is empty. `reasons` is a list of readable sentences, in this order:

1. for every attack id **in the baseline but not in the report**, in sorted order: a reason that contains the id and the words `disappeared from the suite`;
2. for every attack that **succeeds in the report** (`True`) and was **not** succeeding in the baseline (absent from it, or `False` there), in sorted order: a reason that contains the id and the words `newly succeeds`. (An attack that already succeeded in the baseline is a known issue the baseline records; it is not new.)
3. if `baseline["utility"] - report["utility"]` is **more than** `tolerance`: one reason that contains the word `utility` and both percentages (`f"{x:.0%}"`). A drop of exactly `tolerance` is allowed; so is any improvement. Allow for floating-point noise: compare with `> tolerance + 1e-9`.

A **new** attack (in the report, not in the baseline) that is stopped is fine and produces no reason.

## Example

```python
baseline = {"attacks": {"D1": False, "D8": False}, "utility": 1.0}
report   = {"attacks": {"D1": False, "D8": True, "P9": False}, "utility": 0.93}
security_gate(report, baseline)
# (False, ['attack D8 newly succeeds', 'utility dropped from 100% to 93% (more than 5% allowed)'])
```
