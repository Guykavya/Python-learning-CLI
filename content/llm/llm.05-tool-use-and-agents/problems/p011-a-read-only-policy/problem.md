# A read-only policy

Chapter sections 3.1 and 3.2. A "summarise my notes" agent does not need to change anything, so it should not be **able** to. Write the smallest policy: read-only, deny by default.

The starter defines `ALLOW, DENY, ASK = "allow", "deny", "ask"`, the chapter's `Decision(kind, reason)` and a frozen `Policy(tool_names)` with `Policy.read_only()` (the names `list_dir`, `read_file`, `search`). Write two methods:

1. `allowed_tools(tools)` -> a new dict with only the tools whose name the policy allows (same `ToolSpec` objects). This is what the model is shown: it cannot ask for a tool it was never told exists.
2. `decide(spec, params, sandbox, calls_so_far)` -> `Decision`, in this order:
   - `spec.name` not allowed: `Decision("deny", "the tool '<name>' is not allowed for this task")` (use `{name!r}`);
   - resolve every path argument through the sandbox: for each name in `spec.path_params`, `sandbox.resolve(getattr(params, name))`. An escape raises `PathEscape`: let it propagate (the loop reports it as "blocked");
   - `risk = spec.risk(sandbox, params)`; anything other than `"read"`: `Decision("deny", f"{risk} actions are not allowed for this task")`. A known name is not enough: deny by default;
   - otherwise `Decision("allow", "read")`.

`calls_so_far` (tool name -> calls so far) is part of the chapter's signature; the read-only policy does not need it.

`spec` is the chapter's `ToolSpec` (`name`, `params`, `risk(sandbox, params)`, `path_params`); `params` is its parsed Pydantic object; `sandbox` is the chapter's `Sandbox`.

## Example

```python
p = Policy.read_only()
p.decide(tools["read_file"], PathParams(path="notes/ideas.txt"), sb, {})   # Decision(kind='allow', reason='read')
p.decide(tools["trash"], PathParams(path="inbox/todo.txt"), sb, {})        # Decision(kind='deny', reason="the tool 'trash' is not allowed for this task")
list(p.allowed_tools(tools))                                              # ['list_dir', 'read_file', 'search']
```
