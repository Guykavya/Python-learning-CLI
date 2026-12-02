## The three bugs

**Bug 1, the counter never resets.** The step update only ever added:

```python
if errors == len(reply.tool_calls):
    errors_in_a_row += 1
```

so errors accumulated over the whole run. Fix: `errors_in_a_row = errors_in_a_row + 1 if errors == len(reply.tool_calls) else 0`.

**Bug 2, a denial ended the run.** The branch for `not answer.approved` set `state["stop"] = ABORTED` and returned an error. A refusal is information: the model should hear it and continue (rule 6 of section 4.2). Fix:

```python
if not answer.approved:
    return f"the person DENIED this action ({preview}). Do not retry it; continue with something else or explain.", False
```

**Bug 3, every parallel call ran.** The loop called `_handle` for every call in the reply. Fix: enumerate, and answer calls past the limit with `ignored: ...` without running them.

## Why these bugs survive

All three are invisible on the happy path (no errors, no denials, small replies), which is exactly why the chapter tests the guards with **scripted misbehaving models**: a bug in a guard only shows when the guard is needed.

## Cost

No change: the fixes only change which branch runs.

## Another way

Write each guard as a tiny function with its own unit test (`next_error_count(previous, errors, calls)`, `split_calls(calls, limit)`), so the loop only wires tested pieces together.
