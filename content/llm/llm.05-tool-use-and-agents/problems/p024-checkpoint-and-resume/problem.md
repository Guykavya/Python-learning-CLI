# Checkpoint and resume

Chapter sections 6.1 and 6.4. A run can die at any moment: a power cut, Ctrl+C, a crash. With the state saved to a file you can **resume** without starting over. But the chapter warns: it saves **after** each step, so a crash between running a tool and saving repeats that tool on resume. Here you close that hole with a small **journal**: write down that a call is about to run **before** running it, and that it finished **after**. On resume, a call that was started but never finished is **not run again**: the model is told it was interrupted.

Write, for a small agent whose tools are plain functions (`tools[name](**args) -> str`):

1. A dataclass `RunState(task, messages=[], steps=0, started=[], done=[], stop_reason=None, final_text="")` with `to_json()` (a JSON object as text) and `RunState.from_json(text)`; the round trip gives an equal state.
2. `run(model, tools, task, state_path, max_steps=10)` -> the final `RunState`, and `resume(state_path, model, tools, max_steps=10)` -> the final `RunState`. Both share one loop:
   - `messages` starts as `[{"role": "user", "content": task}]`. Each step: stop with `"max_steps"` if `steps >= max_steps`; call `model(messages, sorted(tools))`; `steps += 1`; append `{"role": "assistant", "text", "tool_calls": [{"id", "name", "args"}]}`; no calls -> `"done"` with `final_text`.
   - For each call: append its id to `started` and **save**; run the tool (an `Exception` -> result `error: ...`, `is_error` True; an unknown name -> an error result); append the id to `done`, append `{"role": "tool", "tool_call_id", "name", "content", "is_error"}` and **save**.
   - Save **atomically**: write `state_path` + `.tmp`, then `os.replace`. Save the final state too.
3. `resume` loads the state. If it already has a `stop_reason`, return it without calling the model. Otherwise first answer every call of the **last assistant message** that has no tool result yet: if its id is in `started` (it may or may not have run), add a result containing `interrupted` with `is_error` True and do **not** run it; if it was never started, run it normally. Then continue the loop.

Crashes in the tests are `BaseException`s (like `KeyboardInterrupt`): never catch them.

The tests use the chapter's `ScriptedModel`, `call`, `calls` and `say` (in `conftest.py`): `model(messages, tools, system="")` returns a `ModelReply` whose `tool_calls` are `ToolCall(id, name, args)`.

## Example

```python
model = ScriptedModel([calls(("append", {"line": "a"}), ("append", {"line": "b"}), ("append", {"line": "c"})), say("x")])
run(model, tools, "t", "run.json")       # the process dies right after 'b' was written, before it was marked done
resume("run.json", ScriptedModel([say("all three handled")]), tools)
# a: not run again (done) | b: "interrupted ..." result, not run again | c: run once | then the model answers
```
