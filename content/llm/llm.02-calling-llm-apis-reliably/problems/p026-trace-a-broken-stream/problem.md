# Trace a broken stream

Chapter section 5.4. A normal call fails **before** you have anything, so a retry is clean. A stream can fail **after** text has reached the user; restarting silently would glue two different answers together. The rule: **retry only if nothing reached the user.** Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
class StreamInterrupted(Exception):
    def __init__(self, message, partial_text=""):
        super().__init__(message)
        self.partial_text = partial_text

def fake_stream(pieces, fail_after):
    for i, piece in enumerate(pieces):
        if i >= fail_after:
            raise StreamInterrupted("stream interrupted")
        yield piece

def show(pieces, fail_after):
    shown = ""
    try:
        for piece in fake_stream(pieces, fail_after):
            shown += piece
            print(f"shown: {piece!r}")
        print("complete:", repr(shown))
    except StreamInterrupted as e:
        e.partial_text = shown
        print("interrupted:", e, "| partial:", repr(e.partial_text))
        print("retry silently?", "no: the user already saw text" if shown else "yes: nothing reached the user")

pieces = ["The ", "invoice ", "total ", "is ", "42."]
show(pieces, 3)
show(pieces, 0)
show(pieces, 9)
```

## Example

With `fail_after = 1`, the first piece `'The '` is shown, then the stream breaks; the partial text is `'The '` and the answer to "retry silently?" is no.

## After you answer

In the first case, what should the application do with the partial text instead of restarting silently? Give two options.
