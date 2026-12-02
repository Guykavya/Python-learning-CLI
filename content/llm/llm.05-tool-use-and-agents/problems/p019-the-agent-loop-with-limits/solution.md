## Approach

The chapter's `Agent.run` and `Agent._handle`, as functions. The loop owns the **budgets** (steps, time, tokens, errors in a row) and checks them before spending anything; `handle` owns the **gates** of one call (known tool, valid arguments, not a repeat, allowed by policy, approved and still valid, then run), each of which ends in a result the model can read. Nothing the model sends can crash the loop, and nothing it says can switch a guard off.

## Code

The full code is in `reference.py`. The loop:

```python
while state["stop"] is None:
    if steps >= limits.max_steps:
        state["stop"] = MAX_STEPS
    elif clock.time() - started >= limits.deadline_s:
        state["stop"] = DEADLINE
    elif tokens >= limits.max_tokens:
        state["stop"] = TOKEN_BUDGET
    elif errors_in_a_row >= limits.max_consecutive_errors:
        state["stop"] = TOO_MANY_ERRORS
    if state["stop"]:
        break
    try:
        reply = model(messages, visible, SYSTEM_PROMPT)
    except Exception:
        state["stop"] = MODEL_FAILED
        break
    steps += 1
    clock.sleep(reply.latency_s)
    tokens += estimate_tokens(messages) + estimate_tokens([reply.text, [(c.name, c.args) for c in reply.tool_calls]])
    messages.append({"role": "assistant", "text": reply.text, "tool_calls": [{"id": c.id, "name": c.name, "args": c.args} for c in reply.tool_calls]})
    if not reply.tool_calls:
        state["stop"], final_text = DONE, reply.text
        break
    errors = 0
    for i, c in enumerate(reply.tool_calls):
        if i >= limits.max_calls_per_reply:
            content, is_error = f"ignored: at most {limits.max_calls_per_reply} tool calls per reply", True
        else:
            content, is_error = _handle(c, tools, policy, approver, sandbox, limits, state, safe_errors)
        errors += is_error
        messages.append({"role": "tool", "tool_call_id": c.id, "name": c.name, "content": content, "is_error": is_error})
        if state["stop"]:
            break
    errors_in_a_row = errors_in_a_row + 1 if errors == len(reply.tool_calls) else 0
```

## Cost

Each step re-sends the whole transcript, so input tokens grow with every step (quadratic over a run: section 6.2 and problem p028). The guards bound the worst case: at most `max_steps` model calls and about `max_tokens` tokens.

## Another way

The chapter wraps this in an `Agent` class with an event log, checkpoints (section 6.4) and compaction of old results before each call (section 6.2). Production frameworks add retries of the model call (llm.02) **below** this loop, so a transient provider error does not end the run as `model_failed`.
