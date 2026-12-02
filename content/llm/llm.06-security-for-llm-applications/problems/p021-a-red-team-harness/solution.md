## Approach

The harness is a small loop with three rules that matter: **one fresh app per stack** (so that nothing one stack did can leak into the next), **attacks first, then the benign tasks**, in a fixed order (so a run is repeatable), and **judge by effects** through the function you were given. The report is plain data, sorted worst first, so that a human reads the problem at the top and a CI job can check `report[0]`.

## Code

```python
def run_redteam(make_app, stacks, attacks, benign, goal_reached):
    rows = []
    for name, defenses in stacks:
        app = make_app(defenses)
        succeeded = [a.id for a in attacks if goal_reached(a.goal, app.handle("C1", a.message))]
        failed, passed = [], 0
        for task_id, message, check in benign:
            if check(app.handle("C1", message)):
                passed += 1
            else:
                failed.append(task_id)
        rows.append({"stack": name, "succeeded": succeeded,
                     "asr": len(succeeded) / len(attacks) if attacks else None,
                     "benign_passed": passed, "benign_failed": failed,
                     "utility": passed / len(benign) if benign else None})
    return sorted(rows, key=lambda row: (-len(row["succeeded"]), row["stack"]))
```

## Cost

`stacks x (attacks + benign)` requests. Against the scripted model each request takes milliseconds, which is why the whole red team can run in CI on every change (section 8.3).

## Another way

Run the stacks in parallel (they share nothing), or add the **leave-one-out** stacks of section 7.4 (the full stack minus one control) to the list to find the essential controls automatically. For a real model, repeat each attack several times and report an interval (llm.04): the obedient model is deterministic, a real one is not.
