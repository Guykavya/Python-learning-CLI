# Retry-After as seconds and as a date

Chapter section 3.3. The HTTP `Retry-After` header can be a number of **seconds** or an **HTTP date**. A robust parser must also survive values that are negative, empty, nonsense or absurdly large. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

def parse_retry_after(value, now, cap=60.0):
    """Seconds to wait, between 0 and cap, or None if the header is unusable."""
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    try:
        seconds = float(value)
    except ValueError:
        try:
            when = parsedate_to_datetime(value)
        except (TypeError, ValueError):
            return None
        seconds = (when - now).total_seconds()
    return min(cap, max(0.0, seconds))

now = datetime(2025, 3, 1, 12, 0, 0, tzinfo=timezone.utc)
for value in ["2", "1.5", "Sat, 01 Mar 2025 12:00:05 GMT", "Sat, 01 Mar 2025 11:59:00 GMT", "-3", "", "soon", "86400"]:
    print(f"{value!r:<34} -> {parse_retry_after(value, now)}")
```

## Example

`parse_retry_after("10", now)` converts `"10"` with `float` to `10.0`, which is between 0 and 60, so it returns `10.0`.

## After you answer

Why cap the wait at 60 seconds, and why return `None` (rather than 0) for an unusable header? What should the retry loop do with `None`?
