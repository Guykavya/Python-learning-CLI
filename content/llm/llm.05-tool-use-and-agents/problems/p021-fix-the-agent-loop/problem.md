# Fix the agent loop

Chapter sections 4.2 and 5.1. This problem is the module's `fix` assessment.

`starter.py` holds an agent loop with the same interface as problem p019: `run_agent(model, tools, policy, approver, sandbox, task, limits, clock, safe_errors=())` -> `RunResult(stop_reason, final_text, steps, tokens, messages)`. It runs, and the happy path works, but it has **three bugs** that only show up when something goes wrong. A teammate's bug reports:

1. *"The agent gave up on a task with 'too_many_errors', but it had made progress between its mistakes."*
2. *"I said no to deleting my notes folder, and the agent just stopped. I expected it to tell me what it had done so far."*
3. *"The model asked for six actions in one reply and all six ran, although the limit is four per reply."*

Find and fix the three bugs. Change as little as possible: do not rewrite the loop. The intended behaviour is the chapter's (section 5.1, and the rules in p019's statement):

- a step where **every** call failed adds one to the consecutive-error count; a step with any success **resets** it to 0;
- a person's **no** goes back to the model as a normal result (`is_error` False) and the run continues; only an `abort` answer ends it (`aborted_by_user`);
- calls beyond `limits.max_calls_per_reply` in one reply are **not run**; each still gets a result `ignored: at most N tool calls per reply` (`is_error` True).

The tests use the chapter's scripted models, `Policy`, `ScriptedApprover`, `Limits` and a virtual `Clock` from `conftest.py` (their interfaces are in p019's statement).

## Example

```python
model = ScriptedModel([bad(), bad(), call("list_dir", path="inbox"), bad(), bad(), call("list_dir", path="notes"), say("recovered twice")])
run_agent(model, ...).stop_reason        # should be 'done'; the buggy loop says 'too_many_errors'
```
