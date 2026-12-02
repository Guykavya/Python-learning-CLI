import json
from pathlib import Path


def redact_args(args):
    # TODO: never keep contents
    return dict(args)


class EventLog:
    def __init__(self, path):
        self.path = Path(path)
        self.events = []

    def _write(self, event, **info):
        # TODO: append one JSON line with a sequence number
        row = {"event": event, **info}
        self.events.append(row)
        return row

    def start(self, task):
        return self._write("start", task=task)

    def call(self, step, tool, args, decision, reason=""):
        return self._write("call", step=step, tool=tool, args=args, decision=decision, reason=reason)

    def approval(self, step, tool, args, action_hash, approved):
        return self._write("approval", step=step, tool=tool, args=args, action_hash=action_hash, approved=approved)

    def result(self, step, tool, is_error, content):
        return self._write("result", step=step, tool=tool, is_error=is_error, content=content)

    def stop(self, step, reason):
        return self._write("stop", step=step, reason=reason)

    def read(self):
        return self.events
