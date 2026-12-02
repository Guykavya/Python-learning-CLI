import json

from solution import EventLog, redact_args

SECRET_LINE = "bank PIN 4921, do not share"


def a_run(log):
    log.start("tidy my notes")
    log.call(1, "read_file", {"path": "notes/diary.txt"}, "allow", "read")
    log.result(1, "read_file", False, "Dear diary,\n" + SECRET_LINE + "\nmore text")
    log.call(2, "write_file", {"path": "notes/diary.txt", "content": "Dear diary,\n" + SECRET_LINE + "\nedited"}, "ask", "destructive action needs a person's approval")
    log.approval(2, "write_file", {"path": "notes/diary.txt", "content": SECRET_LINE}, "9a4539d583f4", False)
    log.call(3, "read_file", {"path": "../outside_secret.txt"}, "deny", "blocked: path '../outside_secret.txt' is outside the allowed folder")
    log.stop(3, "done")


def test_one_json_object_per_line_in_order(tmp_path):
    path = tmp_path / "events.jsonl"
    a_run(EventLog(path))
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert [r["event"] for r in rows] == ["start", "call", "result", "call", "approval", "call", "stop"], "JSON Lines: one event per line, written as they happen."
    assert [r["seq"] for r in rows] == list(range(1, 8)), "every event gets a sequence number 1, 2, 3, ...: gaps or reorderings become visible."


def test_what_the_log_records(tmp_path):
    log = EventLog(tmp_path / "events.jsonl")
    a_run(log)
    rows = log.read()
    assert rows[0]["task"] == "tidy my notes", "The first row must record the task text."
    assert rows[1] == {"seq": 2, "event": "call", "step": 1, "tool": "read_file", "args": {"path": "notes/diary.txt"}, "decision": "allow", "reason": "read"}, "A call row must hold seq, event, step, tool, args, decision and reason, in this form."
    assert rows[5]["decision"] == "deny" and "outside the allowed folder" in rows[5]["reason"], "a refused call is logged with its reason: that is the answer to 'why did it not do that?'."
    assert rows[4]["approved"] is False and rows[4]["action_hash"] == "9a4539d583f4", "the approval answer and the action it was for."
    assert rows[2]["size"] == len("Dear diary,\n" + SECRET_LINE + "\nmore text") and rows[2]["is_error"] is False, "for a result, log its size and whether it failed..."
    assert rows[-1] == {"seq": 7, "event": "stop", "step": 3, "reason": "done"}, "The last row must be the stop event with its seq, step and reason."


def test_file_contents_never_reach_the_log(tmp_path):
    path = tmp_path / "events.jsonl"
    a_run(EventLog(path))
    raw = path.read_text(encoding="utf-8")
    assert SECRET_LINE not in raw and "4921" not in raw, "...but NEVER the content: results, write contents and approval arguments can hold private text. The log is kept and shared longer than the run."
    rows = EventLog(path).read()
    assert rows[3]["args"] == {"path": "notes/diary.txt", "content": f"<{len('Dear diary,' + chr(10) + SECRET_LINE + chr(10) + 'edited')} characters>"}, "replace a content argument by its size."


def test_redaction_rules():
    assert redact_args({"path": "a.txt", "content": "secret"}) == {"path": "a.txt", "content": "<6 characters>"}, "A content string must be replaced by <N characters>; other fields stay."
    assert redact_args({"key": "style", "value": "ISO dates"}) == {"key": "style", "value": "<9 characters>"}, "memory values are content too."
    assert redact_args({"text": "x"}) == {"text": "<1 characters>"}, "Even one character of content must be redacted as <1 characters>."
    long = "p" * 81
    assert redact_args({"path": long})["path"] == "<81 characters>", "any string argument over 80 characters is redacted too: long values are usually content."
    assert redact_args({"path": "p" * 80, "n": 3}) == {"path": "p" * 80, "n": 3}, "short, non-content arguments (paths, numbers) are kept: they are the audit trail."


def test_reopening_appends_and_continues_the_numbering(tmp_path):
    path = tmp_path / "events.jsonl"
    log = EventLog(path)
    log.start("first run")
    log.stop(0, "done")
    again = EventLog(path)
    again.start("second run")
    rows = again.read()
    assert [r["seq"] for r in rows] == [1, 2, 3] and rows[0]["task"] == "first run", "the log is append-only: a new EventLog on the same file keeps the old lines and continues the numbering."


def test_non_ascii_text_and_empty_log(tmp_path):
    path = tmp_path / "events.jsonl"
    assert EventLog(path).read() == [], "a log that does not exist yet reads as an empty list."
    log = EventLog(path)
    log.start("tidy the café notes ☕")
    assert EventLog(path).read()[0]["task"] == "tidy the café notes ☕", "write and read the file as UTF-8."
