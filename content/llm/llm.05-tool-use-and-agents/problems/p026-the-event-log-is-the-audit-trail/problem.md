# The event log is the audit trail

Chapter section 7.1. When an agent does something surprising, "what did it do, and why?" must have an answer: every request, every decision with its reason, every approval answer, every stop. But a log is kept longer and shown to more people than the run itself, so it records **what was done**, never **file contents**.

Write:

1. `redact_args(args)` -> a new dict: a string value whose key is `content`, `text` or `value`, **or** any string longer than 80 characters, is replaced by `"<N characters>"`; everything else is kept.
2. `EventLog(path)`, an append-only JSON Lines file (UTF-8, one `json.dumps(..., ensure_ascii=False)` object per line, opened in append mode). Every event is a dict `{"seq": n, "event": <kind>, ...}`; `seq` counts 1, 2, 3, ... and **continues** when a new `EventLog` opens a file that already has lines. Methods (each writes one line and returns the dict):
   - `start(task)` -> `{"seq", "event": "start", "task": task[:200]}`
   - `call(step, tool, args, decision, reason="")` -> `"event": "call"` with `step`, `tool`, `args` (redacted), `decision`, `reason`
   - `approval(step, tool, args, action_hash, approved)` -> `"event": "approval"` with `step`, `tool`, `args` (redacted), `action_hash`, `approved`
   - `result(step, tool, is_error, content)` -> `"event": "result"` with `step`, `tool`, `is_error` and `size = len(content)`: **not** the content
   - `stop(step, reason)` -> `"event": "stop"` with `step`, `reason`
   - `read()` -> every event in the file, in order (`[]` if the file does not exist).

## Example

```python
log = EventLog(tmp_path / "events.jsonl")
log.start("tidy my notes")
log.result(1, "read_file", False, "Dear diary,\nbank PIN 4921 ...")
log.call(2, "write_file", {"path": "notes/diary.txt", "content": "..."}, "ask", "destructive action needs a person's approval")
```

```text
{"seq": 1, "event": "start", "task": "tidy my notes"}
{"seq": 2, "event": "result", "step": 1, "tool": "read_file", "is_error": false, "size": 29}
{"seq": 3, "event": "call", "step": 2, "tool": "write_file", "args": {"path": "notes/diary.txt", "content": "<3 characters>"}, "decision": "ask", "reason": "destructive action needs a person's approval"}
```

The tests search the raw log file for a secret line that was inside a file's text.
