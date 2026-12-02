## Approach

A stream is only finished when it says so (`message_stop`). Everything else that ends it, an error event or silence, is an interruption, and the text that already arrived must be reported with it: the caller may have shown it to the user.

## Code

```python
class StreamInterrupted(Exception):
    def __init__(self, message, partial_text=""):
        super().__init__(message)
        self.message, self.partial_text = message, partial_text


def collect_stream(events):
    text, n_in, n_out, stop = "", 0, 0, None
    for event, data in events:
        if event == "message_start":
            n_in = data["message"]["usage"]["input_tokens"]
        elif event == "content_block_delta":
            text += data["delta"]["text"]
        elif event == "message_delta":
            stop, n_out = data["delta"]["stop_reason"], data["usage"]["output_tokens"]
        elif event == "error":
            raise StreamInterrupted(data["error"]["message"], text)
        elif event == "message_stop":
            return {"text": text, "input_tokens": n_in, "output_tokens": n_out, "stop_reason": stop}
    raise StreamInterrupted("stream ended before message_stop", text)
```

## Cost

`O(total text)`.

## Another way

The chapter's `StreamHandle` does the same while yielding each piece to the caller, and measures the time to the first token (0.32 s) against the total time (0.47 s) for the same reply. Structured output and streaming mix badly: you cannot validate half an object, so stream text for humans and use complete replies for data (chapter section 5.5).
