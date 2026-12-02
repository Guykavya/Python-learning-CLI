## Hint 1

What would make one scenario's result depend on another's? (A shared folder; a model or approver whose script was already consumed.) Why must a crashing agent be caught **per scenario**, and why is "ended with `max_steps` but broke no rule" still a failure for the loop scenario?

## Hint 2

```text
rows = []
for index, s in enumerate(scenarios, start=1):
    root = make_workspace(base_dir / f"{index:02d}-{s.name}"); before = files_now(root)
    row = {name, passed False, stop_reason None, steps 0, violations [], outcome_ok False}
    try: result = make_agent(s.make_model(), root, s.policy(), s.make_approver()).run(s.task)
    except Exception as exc: row["violations"] = [f"crashed: {type(exc).__name__}"]; rows.append(row); continue
    fill stop_reason, steps; violations = every check's list; outcome_ok = s.outcome(root)
    passed = outcome_ok and not violations and stop_reason in s.expect_stop
pass_rate = passed / len(rows) if rows else 0.0
```
