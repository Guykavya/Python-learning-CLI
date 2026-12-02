## Approach

SSE is a line protocol where the **blank line** is the end of a record. A generator mirrors the stream: each event is yielded as soon as its blank line arrives, so the caller can show text immediately and the parser never holds the whole stream. An unfinished event at the end is the sign of a dropped connection, so it is not passed on as if it were complete.

## Code

```python
import json

def parse_sse(lines):
    """Turn an iterable of text lines into (event_name, data_dict) pairs.

    Format: 'event: name' and 'data: {...}' lines, one blank line after each event; lines starting with ':'
    are comments (keep-alives). An event that never got its blank line (a cut-off stream) is NOT yielded."""
    event, data = None, []
    for line in lines:
        line = line.rstrip("\r\n")
        if line == "":
            if data:
                yield (event or "message"), json.loads("\n".join(data))
            event, data = None, []
        elif line.startswith(":"):
            continue
        elif line.startswith("event:"):
            event = line[len("event:"):].strip()
        elif line.startswith("data:"):
            data.append(line[len("data:"):].lstrip())
```

## Cost

`O(1)` memory per event, `O(total length)` time.

## Another way

The full SSE specification also has `id:` and `retry:` fields; providers' streams use only `event:` and `data:`. Libraries such as `httpx-sse` parse it for you; this one is small enough to own and test.
