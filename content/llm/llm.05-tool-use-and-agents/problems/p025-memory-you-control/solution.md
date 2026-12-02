## Approach

Memory is **data shown with authority**, so it is validated like any untrusted input: a strict key pattern, one line, a size cap, a cap on the number of keys, and read-only keys for what the person set. Refusing (instead of truncating) keeps the stored note equal to what the model asked for, and the error tells the model how to fix it. Sorting the keys makes the prompt deterministic (and cache-friendly: the same notes give the same prompt).

## Code

```python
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

def system_prompt(self, base):
    if not self._notes:
        return base
    lines = "\n".join(f"- {k}: {self._notes[k]}" for k in sorted(self._notes))
    return f"{base}\n\nYour saved notes:\n{lines}"
```

## Cost

`O(len(value))` per save; the prompt grows by at most `max_keys × (max_value_chars + 45)` characters, which is the point of the limits: memory has a known worst-case cost on every call.

## Another way

Show the notes as a JSON object (`json.dumps(notes, sort_keys=True)`) in a clearly marked data block instead of bullet lines: quotes and escapes then make it impossible for a value to look like a new line of instructions. Still keep the limits.
