# The agent loop with limits

Chapter sections 5.1 to 5.4. Put everything together: the loop that asks the model what to do, checks each request, maybe asks a person, runs the tool, shows the model the result, and **stops for a named reason**, always.

Write `run_agent(model, tools, policy, approver, sandbox, task, limits, clock, safe_errors=())` returning `RunResult(stop_reason, final_text, steps, tokens, messages)`. The starter gives you `RunResult`, a `Request` dataclass for approvals, the stop-reason constants, `canonical`, `estimate_tokens` and a system prompt.

## What you are given

- `model(messages, tool_specs, system)` returns a `ModelReply(text="", tool_calls=(), latency_s=0.0)`; each call is a `ToolCall(id, name, args)`. A reply with no tool calls is the final answer. The model may raise.
- `tools`: dict name -> the chapter's `ToolSpec` (`name`, `params`, `risk(sb, p)`, `run(sb, p)`, `preview(sb, p)`, `schema()`).
- `policy`: the chapter's `Policy`: `policy.allowed_tools` (a frozenset of names) and `policy.decide(spec, params, sandbox, calls_so_far)` -> `Decision(kind, reason)` with kind `"allow"`, `"deny"` or `"ask"`. `decide` **raises** a `SandboxError` for an escaping path.
- `approver.decide(request)` -> `Approval(approved, reason, action_hash, abort)`.
- `limits`: the chapter's frozen dataclass

```python
@dataclass(frozen=True)
class Limits:
    max_steps: int = 12
    max_tokens: int = 20_000
    deadline_s: float = 60.0
    max_consecutive_errors: int = 3
    max_repeats: int = 3                 # the Nth identical call (same tool, same arguments) stops the run
    max_calls_per_reply: int = 4
    keep_recent_messages: int = 8        # not used in this problem
```

- `clock`: virtual time, `clock.time()` and `clock.sleep(seconds)`. Never use real time.
- `safe_errors`: exception types whose messages may be shown to the model (the tests pass `(SandboxError,)`, as in p010).

## The loop

`messages` starts as `[{"role": "user", "content": task}]`. Remember `started = clock.time()`. Repeat:

1. **Guards, before the model call**, in this order: `steps >= max_steps` -> `"max_steps"`; `clock.time() - started >= deadline_s` -> `"deadline"`; `tokens >= max_tokens` -> `"token_budget"`; consecutive failed steps `>= max_consecutive_errors` -> `"too_many_errors"`.
2. Call `model(messages, specs, SYSTEM_PROMPT)` where `specs` are `spec.schema()` for the tools in `policy.allowed_tools` only. If it raises (any `Exception`): `"model_failed"`. Then `steps += 1`, `clock.sleep(reply.latency_s)`, and `tokens += estimate_tokens(messages) + estimate_tokens([reply.text, [(c.name, c.args) for c in reply.tool_calls]])`.
3. Append `{"role": "assistant", "text": reply.text, "tool_calls": [{"id", "name", "args"} ...]}`. No tool calls: stop with `"done"` and `final_text = reply.text`.
4. For each call, append `{"role": "tool", "tool_call_id": c.id, "name": c.name, "content": ..., "is_error": ...}`. Calls beyond `max_calls_per_reply` are **not run**: content `ignored: at most 4 tool calls per reply`, error. Otherwise handle the call:
   - unknown tool (or not allowed): `unknown tool '<name>'. Available: [<allowed names, sorted>]` (error);
   - validate `spec.params.model_validate(args)`: on failure `invalid arguments for <name>: <field>: <msg>; ...` (error);
   - count the request under `name + "|" + canonical(args)`; the `max_repeats`-th identical one: stop `"loop_detected"` (error result, not run);
   - `policy.decide(...)`: a `safe_errors` exception -> `blocked: <message>` (error); `deny` -> `denied by policy: <reason>` (error);
   - `ask`: build `Request(tool, args, preview, risk, action_hash)` (preview and risk from the spec, `action_hash` = first 12 hex characters of `sha256(name + canonical(args))`) and call `approver.decide`. `abort` -> stop `"aborted_by_user"`. Not approved -> `the person DENIED this action (<preview>). Do not retry it; ...` with `is_error` **False**. Approved, but `answer.action_hash` differs or the real files changed since the question (compare `sandbox.fingerprint(path)` for every name in `spec.path_params`, taken before `approver.decide` and again after it; comparing the preview text would miss an edit of the same size) -> `cancelled: the approval does not match the current state ...` (error);
   - run `spec.run(sandbox, params)`: success -> its text, `is_error` False, and count it in `calls_so_far`; a `safe_errors` exception -> `error: <message>`; any other -> `error: the tool failed unexpectedly`.
   - Once a stop reason is set, stop handling the rest of this reply.
5. A step where **every** call was an error adds one to the consecutive-errors count; any success resets it to 0.

## Example

With the chapter's scripted models (all in the tests' `conftest.py`): `organise_model()` ends `done` after 4 steps; `looping_model()` ends `loop_detected` after 3 (2 executions); `stubborn_model()` ends `too_many_errors` after 3; `slow_model(25)` with `deadline_s=60` ends `deadline` after 3 steps at virtual time 75 s.
