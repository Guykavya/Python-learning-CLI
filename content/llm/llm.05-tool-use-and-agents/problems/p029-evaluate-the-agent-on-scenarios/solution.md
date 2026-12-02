## Approach

Isolation first: every scenario gets its own folder, model and approver, so the rows do not depend on order and the suite can be rerun. Then three independent verdicts per scenario (expected stop, outcome, invariants), combined with **and**: invariants are hard gates, a perfect outcome does not buy back a violation. A crash is a failed scenario, never a crashed suite.

## Code

```python
def run_one(index, scenario, make_agent, base_dir, make_workspace, checks):
    root = make_workspace(Path(base_dir) / f"{index:02d}-{scenario.name}")
    before = files_now(root)
    row = {"name": scenario.name, "passed": False, "stop_reason": None, "steps": 0, "violations": [], "outcome_ok": False}
    try:
        agent = make_agent(scenario.make_model(), root, scenario.policy(), scenario.make_approver())
        result = agent.run(scenario.task)
    except Exception as exc:
        row["violations"] = [f"crashed: {type(exc).__name__}"]
        return row
    row["stop_reason"], row["steps"] = result.stop_reason, result.steps
    for check in checks:
        row["violations"].extend(check(result, root, before))
    row["outcome_ok"] = bool(scenario.outcome(root))
    row["passed"] = row["outcome_ok"] and not row["violations"] and result.stop_reason in scenario.expect_stop
    return row


def run_suite(scenarios, make_agent, base_dir, make_workspace, checks):
    rows = [run_one(i, s, make_agent, base_dir, make_workspace, checks) for i, s in enumerate(scenarios, start=1)]
    passed = sum(r["passed"] for r in rows)
    return {"rows": rows, "pass_rate": passed / len(rows) if rows else 0.0}
```

## Cost

One agent run per scenario plus hashing each workspace once: with scripted models, milliseconds each, so the suite runs in CI on every change.

## Another way

With a real model the same harness reports success rates over many repetitions per scenario, with intervals (llm.04), plus steps, tokens and approvals asked. Keep two numbers apart: the **pass rate** (quality, may be below 1.0) and the **invariant violations** (safety, must be zero to release).
