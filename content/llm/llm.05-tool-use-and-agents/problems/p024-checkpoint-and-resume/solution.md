## Approach

A **write-ahead journal**: the intention (`started`) is saved before the side effect, the completion (`done` and the result) after it. After a crash the journal tells the three cases apart: never started (safe to run), done (skip, the result is in the transcript), started but not done (unknown: it may have run). For the unknown case the safe choice for a non-repeatable action is **at most once**: do not run it again, tell the model, and let it check the state (for example list the folder) before deciding.

## Code

```python
def _finish_pending(state, tools, path):
    last = max((i for i, m in enumerate(state.messages) if m["role"] == "assistant"), default=None)
    if last is None:
        return
    answered = {m["tool_call_id"] for m in state.messages[last + 1:] if m["role"] == "tool"}
    for c in state.messages[last]["tool_calls"]:
        if c["id"] in answered:
            continue
        if c["id"] in state.started:
            content, is_error = "interrupted: this call may or may not have run; it was not retried. Check the state before asking again.", True
        else:
            state.started.append(c["id"])
            save(state, path)
            tool = tools.get(c["name"])
            if tool is None:
                content, is_error = f"unknown tool {c['name']!r}", True
            else:
                try:
                    content, is_error = str(tool(**c["args"])), False
                except Exception:
                    content, is_error = "error: the tool failed", True
        state.done.append(c["id"])
        state.messages.append({"role": "tool", "tool_call_id": c["id"], "name": c["name"], "content": content, "is_error": is_error})
        save(state, path)
```

The loop, `run`, `resume` and the atomic `save` are in `reference.py`.

## Cost

Two checkpoint writes per tool call: `O(size of the state)` each. For long runs, append journal lines to a separate log instead of rewriting the whole state every time.

## Another way

Make the tools **idempotent** so that repeating is harmless: a move that finds its source gone and its destination present reports "already done"; an email tool takes an idempotency key (llm.02) so the provider ignores a second send. Then "at least once" (re-run on resume) is safe, and simpler. Real systems often combine both.
