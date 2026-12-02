# An honest approval request, and stale approvals

Chapter section 4.2. An approval is a small protocol. The person must see **what will really happen** (computed by our code, not the model's description), the yes must be **bound to one exact action**, and the action must be **re-checked** before it runs: if the files changed between the question and the answer, the approval is **stale** and the action is cancelled.

A tempting way to re-check is to compare the preview again. That misses an edit that keeps the size (the preview says "22 characters" both times), so the chapter's agent compares a **fingerprint of the content** instead (`Sandbox.fingerprint`, a hash of the real bytes, kept in the request as `state_hash`). Here you build the whole protocol yourself, as standalone functions: the action hash, a fingerprint of every target, the request, and the check right before running.

Write:

1. `action_hash(tool, args)` -> the first 12 hex characters of `sha256(tool + canonical JSON of args)`, where canonical means `json.dumps(args, sort_keys=True, separators=(",", ":"))`.
2. `fingerprint(sandbox, rels)` -> a sha256 hex digest of the **current** state of each root-relative path in `rels` (resolve each with `sandbox.resolve`): a file's bytes; for a folder, every file inside it (relative name and bytes, in sorted order); or the word `missing`. Include each path's name too.
3. A frozen dataclass `ApprovalRequest(tool, args, preview, risk, action_hash, fingerprint, claimed="")` with `ApprovalRequest.make(sandbox, spec, args, claimed="")`: parse `args` with `spec.params.model_validate`, and fill `preview = spec.preview(sandbox, params)`, `risk = spec.risk(sandbox, params)`, the action hash, and the fingerprint of every path argument (`spec.path_params`, for `move` both `src` and `dst`). `claimed` is what the model **said** it was doing: stored for the log, never used as the preview.
4. `execute_if_still_valid(sandbox, spec, request, approval)` -> a dict `{"status": ..., "content": ...}`:
   - `approval.approved` false: status `"denied"`, content containing `DENIED` and the request's preview; nothing runs;
   - the approval's `action_hash` differs from the request's, **or** `action_hash(request.tool, request.args)` no longer equals `request.action_hash` (the args dict was changed after asking): `"cancelled"`;
   - the fingerprint of the targets **now** differs from `request.fingerprint`: `"cancelled"`, content containing `current state`;
   - otherwise run `spec.run(sandbox, params)`: `"done"` with its text.

`approval` is the chapter's `Approval(approved, reason, action_hash, abort)`; `spec` the chapter's `ToolSpec`; `sandbox` the chapter's `Sandbox`.

## Example

```python
req = ApprovalRequest.make(sb, tools["trash"], {"path": "inbox/todo.txt"}, claimed="removing a duplicate")
req.preview          # 'TRASH the file inbox/todo.txt (22 characters)'
# ... the person says yes, but meanwhile someone rewrites inbox/todo.txt with 22 other characters ...
execute_if_still_valid(sb, tools["trash"], req, Approval(True, "approved", req.action_hash))
# {'status': 'cancelled', 'content': 'cancelled: the approval does not match the current state; ask again if you still want this'}
```
