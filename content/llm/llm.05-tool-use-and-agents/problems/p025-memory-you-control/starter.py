import re

KEY_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,39}")


class Memory:
    def __init__(self, initial=None, protected=frozenset(), max_keys=20, max_value_chars=500):
        self._notes = dict(initial or {})
        self.protected = frozenset(protected)
        self.max_keys, self.max_value_chars = max_keys, max_value_chars

    def remember(self, key, value):
        # TODO: every limit in problem.md
        self._notes[key] = value[: self.max_value_chars]
        return {"is_error": False, "content": f"saved note {key!r}"}

    def as_dict(self):
        return self._notes

    def system_prompt(self, base):
        # TODO: fixed format
        return base + str(self._notes)
