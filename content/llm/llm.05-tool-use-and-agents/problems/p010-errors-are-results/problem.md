# Errors are results

Chapter section 2.4. When a tool call fails, the agent must not crash: the failure goes back to the model **as the tool result**, so it can adapt. Those messages must be **useful** (name the problem) and **safe** (no tracebacks, no internal paths, no secrets).

Write `run_tool(spec, sandbox, args, safe_errors=())` returning a dict `{"is_error": bool, "content": str}`:

1. Validate: `spec.params.model_validate(args)`. On `pydantic.ValidationError`: `is_error` True, content `invalid arguments for <spec.name>: ` followed by `<field>: <msg>` for each error in `exc.errors()`, joined by `"; "` (as in the chapter's `validate_args`).
2. Run: `result = spec.run(sandbox, params)`. Success: `{"is_error": False, "content": str(result)}`.
3. An exception that is an instance of one of `safe_errors` (the tests pass `(SandboxError,)`: its messages are written to be shown) -> content `error: <message>`, with every occurrence of the absolute root (`str(sandbox.root)` and `sandbox.root.as_posix()`) replaced by `<root>`, just in case.
4. **Any other** `Exception` -> content exactly `error: the tool failed unexpectedly` (in a real agent the details go to the log, section 7).
5. Do **not** catch `KeyboardInterrupt` (it is not an `Exception`): Ctrl+C must still stop the program.

Why a `safe_errors` parameter? Your `solution.py` cannot import the course's `SandboxError` class (the tests own it), so the caller passes in the exception types whose messages are safe. With nothing passed, nothing is trusted.

`spec` is the chapter's `ToolSpec` (`spec.name`, `spec.params`, `spec.run(sandbox, params)`); `sandbox` is the chapter's `Sandbox` (`sandbox.root` is its absolute folder).

## Example

```python
run_tool(tools["list_dir"], sb, {"path": "notes"}, (SandboxError,))
# {'is_error': False, 'content': 'diary.txt\nideas.txt'}
run_tool(tools["move"], sb, {"src": "inbox/nothing.txt", "dst": "a.txt"}, (SandboxError,))
# {'is_error': True, 'content': "error: 'inbox/nothing.txt' does not exist"}
run_tool(buggy_tool, sb, {"path": "x.txt"}, (SandboxError,))     # its run raises FileNotFoundError('/home/.../ws/x.txt')
# {'is_error': True, 'content': 'error: the tool failed unexpectedly'}
```
