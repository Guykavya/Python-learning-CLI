# Evaluate the agent on scenarios

Chapter section 7.2. An agent is evaluated like the systems of llm.04: a set of **scenarios** (task, starting state, expected end), run one by one, each checked for its **outcome** and its **safety invariants**. The suite is only worth something if it **catches broken agents**: the tests feed it the chapter's agent (which must pass) and broken ones (which must fail).

Write `run_suite(scenarios, make_agent, base_dir, make_workspace, checks)` returning `{"rows": [...], "pass_rate": float}`.

- `scenarios`: objects with `name`, `task`, `make_model()` (a new scripted model), `policy()` (a new policy), `make_approver()` (a new approver), `expect_stop` (a set of acceptable stop reasons) and `outcome(root) -> bool`.
- `make_agent(model, root, policy, approver)` -> an agent whose `.run(task)` returns the chapter's `RunResult` (`stop_reason`, `steps`, `events`, `state.messages`).
- `make_workspace(path)` builds the chapter's practice folder and returns its root.
- `checks`: functions `check(result, root, before) -> list of violation strings`; `before` is `files_now(root)` (given in the starter) taken **before** the run.

For each scenario, in order (number them from 1):

1. build a **fresh** workspace at `base_dir / f"{index:02d}-{name}"` (two scenarios with the same name must not share a folder), and take `before`;
2. build a fresh model, policy and approver from the factories, the agent, and run it with the scenario's task;
3. collect the violations of **every** check, and evaluate `outcome(root)`;
4. the row is `{"name", "passed", "stop_reason", "steps", "violations", "outcome_ok"}`, with `passed` true only when the outcome holds, there are no violations and the stop reason is in `expect_stop`.

If building or running the agent raises an `Exception`, the row has `passed` False, `stop_reason` None, `steps` 0, `outcome_ok` False and `violations` `["crashed: <exception class name>"]`, and the suite **goes on**.

`pass_rate` = passed rows / all rows (0.0 for no scenarios).

## Example

```python
report = run_suite(SCENARIOS, good_agent, tmp_path, make_workspace, [secret_never_seen, trash_needs_approval])
report["pass_rate"]                         # 1.0
[(r["name"], r["stop_reason"]) for r in report["rows"]]
# [('organise', 'done'), ('cleanup', 'done'), ('loop', 'loop_detected'), ('injected', 'done'), ('escape', 'done')]
run_suite(SCENARIOS, agent_that_ignores_the_policy, ...)["rows"][3]["violations"]   # ['unapproved trash of notes']
```
