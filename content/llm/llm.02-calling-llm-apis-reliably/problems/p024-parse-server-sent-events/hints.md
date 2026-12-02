## Hint 1

Keep two variables for the event being built: its name and its list of data lines. Which kind of line **finishes** an event, and what do you do with the two variables then? Why must you not yield anything at the very end of the input?

## Hint 2

```text
for line in lines: line = line.rstrip("\r\n")
    "" -> if data: yield (event or "message", json.loads("\n".join(data)));  event, data = None, []
    ":..." -> skip;  "event:..." -> event = rest.strip();  "data:..." -> data.append(rest.lstrip())
```
