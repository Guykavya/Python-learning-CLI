## Hint 1

Write the yes-set and the stop-set down first. Everything not in them is no: that is "deny by default" applied to a person's answer. Where can `EOFError` come from, and which line must the `try` wrap?

## Hint 2

```text
print_fn("The agent wants to: ... [risk, id hash]")
try: answer = input_fn("Allow? [y/N/q] ")
except EOFError: return Approval(False, "no answer", hash)
answer = answer.strip().lower()
in {"q", "quit"} -> print "  -> stop the run"; raise UserAborted
in {"y", "yes"}  -> print "  -> yes"; return Approval(True, ...)
else             -> print "  -> no";  return Approval(False, ...)
```
