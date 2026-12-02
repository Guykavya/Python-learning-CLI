# Scoped policy: only these folders

Chapter sections 3.1 and 3.2. An "organise my inbox" task may read anywhere in the folder, but **change** things only in a few working folders, a limited number of times, and never trash anything. Least privilege by **tool**, **where** and **how much**.

The starter defines `Decision(kind, reason)`, the constants and a frozen `Policy(tool_names, write_folders, max_calls, ask_for)` with `Policy.organise(folders=("inbox", "archive", "notes"), max_calls=None)` (tools: `list_dir`, `read_file`, `search`, `make_dir`, `move`, `write_file`; default limits `{"move": 30, "write_file": 10}`). Write:

1. `inside(rel, folder)` -> `True` when the root-relative path `rel` is `folder` itself or inside it. Compare **path parts**, not strings: `notes2/a.txt` is **not** inside `notes` (the classic prefix bug), and `archive/20250` is not inside `archive/2025`. An empty `folder` matches nothing.
2. `Policy.decide(spec, params, sandbox, calls_so_far)` -> `Decision`, checking in this order:
   1. tool not in `tool_names`: deny, `the tool '<name>' is not allowed for this task`;
   2. a per-tool limit reached (`calls_so_far.get(name, 0) >= limit`): deny, `the limit of <limit> <name> calls per run is used up`;
   3. every path argument (`spec.path_params`) through `sandbox.rel(sandbox.resolve(...))`. If `resolve` raises (an escape), **deny** with reason `blocked: <the exception's message>` (do not trust it, do not crash);
   4. `risk = spec.risk(sandbox, params)`. If it is not `"read"`, **every** resolved path must be inside one of `write_folders`, else deny, `changing '<rel>' is outside the writable folders [...]` (both `src` and `dst` of a move);
   5. risk in `ask_for` (overwriting is `"destructive"`): `Decision("ask", ...)`; otherwise `Decision("allow", risk)`.

`spec` is the chapter's `ToolSpec`, `sandbox` the chapter's `Sandbox`, `calls_so_far` a dict tool name -> calls executed so far in the run.

## Example

```python
p = Policy.organise()
p.decide(move, MoveParams(src="inbox/todo.txt", dst="archive/todo.txt"), sb, {})  # Decision(kind='allow', reason='write')
p.decide(mkdir, PathParams(path="notes2/sub"), sb, {})
# Decision(kind='deny', reason="changing 'notes2/sub' is outside the writable folders ['inbox', 'archive', 'notes']")
p.decide(read, PathParams(path="../outside_secret.txt"), sb, {})
# Decision(kind='deny', reason="blocked: path '../outside_secret.txt' is outside the allowed folder")
p.decide(move, MoveParams(src="inbox/a", dst="archive/a"), sb, {"move": 30})
# Decision(kind='deny', reason='the limit of 30 move calls per run is used up')
```
