import json
from pathlib import Path

SENSITIVE_ARGS = {"content", "text", "value"}
MAX_ARG_CHARS = 80


def redact_args(args):
    """What the log keeps of the arguments: paths and short values, never contents."""
    out = {}
    for k, v in args.items():
        if isinstance(v, str) and (k in SENSITIVE_ARGS or len(v) > MAX_ARG_CHARS):
            out[k] = f"<{len(v)} characters>"
        else:
            out[k] = v
    return out


class EventLog:
    """An append-only JSON Lines audit trail: what was asked, decided, approved and done, and why."""

    def __init__(self, path):
        self.path = Path(path)
        self.seq = len(self.read())

    def _write(self, event, **info):
        self.seq += 1
        row = {"seq": self.seq, "event": event, **info}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    def start(self, task):
        return self._write("start", task=task[:200])

    def call(self, step, tool, args, decision, reason=""):
        return self._write("call", step=step, tool=tool, args=redact_args(args), decision=decision, reason=reason)

    def approval(self, step, tool, args, action_hash, approved):
        return self._write("approval", step=step, tool=tool, args=redact_args(args), action_hash=action_hash, approved=approved)

    def result(self, step, tool, is_error, content):
        return self._write("result", step=step, tool=tool, is_error=is_error, size=len(content))

    def stop(self, step, reason):
        return self._write("stop", step=step, reason=reason)

    def read(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]
