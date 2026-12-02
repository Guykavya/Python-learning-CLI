class StreamInterrupted(Exception):
    def __init__(self, message, partial_text=""):
        super().__init__(message)
        self.message, self.partial_text = message, partial_text


def collect_stream(events):
    text = ""
    for event, data in events:
        if event == "content_block_delta":
            text += data["delta"]["text"]
    return {"text": text, "input_tokens": 0, "output_tokens": 0, "stop_reason": "end_turn"}
