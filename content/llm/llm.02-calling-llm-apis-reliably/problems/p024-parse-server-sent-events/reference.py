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
