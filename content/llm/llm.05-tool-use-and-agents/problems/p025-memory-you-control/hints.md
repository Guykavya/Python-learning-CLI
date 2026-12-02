## Hint 1

The notes end up in the system prompt. Think like an attacker who controls a file the model reads: what could they make the model "remember"? A very long value? A value with a newline and a line that looks like a rule? Overwriting the user's name? An endless number of keys? Each limit answers one of these.

## Hint 2

```text
remember(key, value):
    not KEY_PATTERN.fullmatch(key)        -> error
    value not str / has \n or \r          -> error
    len(value) > max_value_chars          -> error "too long"
    key in protected                      -> error "protected"
    key not in notes and len(notes) >= max_keys -> error "full"
    notes[key] = value; return ok
system_prompt(base): base if no notes else base + "\n\nYour saved notes:\n" + "\n".join("- k: v" for k sorted)
```
