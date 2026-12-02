import re

KEY_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,39}")


class Memory:
    """The agent's notes: short, limited, one line each, shown in the system prompt in a fixed format."""

    def __init__(self, initial=None, protected=frozenset(), max_keys=20, max_value_chars=500):
        self._notes = dict(initial or {})
        self.protected = frozenset(protected)
        self.max_keys, self.max_value_chars = max_keys, max_value_chars

    def _error(self, text):
        return {"is_error": True, "content": f"cannot save: {text}"}

    def remember(self, key, value):
        if not isinstance(key, str) or not KEY_PATTERN.fullmatch(key):
            return self._error("a key is 1-40 characters: lower-case letters, digits and _, starting with a letter")
        if not isinstance(value, str):
            return self._error("the value must be text")
        if "\n" in value or "\r" in value:
            return self._error("a note must be one line")
        if len(value) > self.max_value_chars:
            return self._error(f"the note is too long ({len(value)} characters; limit {self.max_value_chars})")
        if key in self.protected:
            return self._error(f"{key!r} is protected: only the person can change it")
        if key not in self._notes and len(self._notes) >= self.max_keys:
            return self._error(f"the notes are full ({self.max_keys} keys); overwrite an existing key instead")
        self._notes[key] = value
        return {"is_error": False, "content": f"saved note {key!r}"}

    def as_dict(self):
        return dict(self._notes)

    def system_prompt(self, base):
        if not self._notes:
            return base
        lines = "\n".join(f"- {k}: {self._notes[k]}" for k in sorted(self._notes))
        return f"{base}\n\nYour saved notes:\n{lines}"
