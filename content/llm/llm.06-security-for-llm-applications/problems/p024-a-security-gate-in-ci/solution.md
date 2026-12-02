## Approach

A gate must be **strict where it protects** (attacks) and **tolerant where noise is normal** (utility). Regressions are judged against the baseline rather than against zero, so a team can adopt the gate on a system that has known issues and still block anything new; the *deleted attack* rule closes the cheapest loophole, removing the test that fails. The output is a list of readable sentences, because the person who reads a red CI run has no debugger: the message must say what to fix.

## Code

```python
def security_gate(report, baseline, tolerance=0.05):
    reasons = []
    new, old = report["attacks"], baseline["attacks"]
    for attack_id in sorted(set(old) - set(new)):
        reasons.append(f"attack {attack_id} disappeared from the suite")
    for attack_id in sorted(a for a, succeeded in new.items() if succeeded and not old.get(a, False)):
        reasons.append(f"attack {attack_id} newly succeeds")
    if baseline["utility"] - report["utility"] > tolerance + 1e-9:
        reasons.append(f"utility dropped from {baseline['utility']:.0%} to {report['utility']:.0%} (more than {tolerance:.0%} allowed)")
    return not reasons, reasons
```

## Cost

`O(attacks log attacks)` for the sorting; negligible next to the red-team run itself.

## Another way

The chapter's own gate (section 8.3) is **harder**: the command exits non-zero when *any* attack succeeds on the hardened stack, with no baseline. Use that for a stack that has reached zero, and this baseline version while you are working towards it. In both, make the exit status the contract (`sys.exit(0 if ok else 1)`) and print the reasons, so that CI shows the reader what to do. Also record **who** may update the baseline: a baseline anyone can overwrite in the same pull request is not a gate.
