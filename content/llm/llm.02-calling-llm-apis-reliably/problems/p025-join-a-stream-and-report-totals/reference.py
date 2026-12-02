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
