"""conftest: the chapter's code (section 1.2 and section 3), copied verbatim: the test bench. You never import this file in solution.py."""
from __future__ import annotations

import json
import math
import random
import re
import time
from dataclasses import dataclass, field

import httpx


import json
import math
from dataclasses import dataclass, field

import httpx


class VirtualClock:
    """Time that only moves when we say so, so a test can 'wait' 30 seconds instantly."""

    def __init__(self) -> None:
        self.now = 0.0

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += max(0.0, seconds)


def estimate_tokens(text: str) -> int:
    return math.ceil(len(text) / 4) if text else 0


@dataclass
class Step:
    kind: str                       # "ok" | "status" | "slow" | "garbage"
    text: str = ""
    code: int = 200
    stop_reason: str = "end_turn"
    retry_after: float | None = None
    seconds: float = 0.0
    message: str = ""
    fail_after: int | None = None   # streaming only: send this many chunks, then an error event


def ok(text: str, stop_reason: str = "end_turn", fail_after: int | None = None) -> Step:
    return Step("ok", text=text, stop_reason=stop_reason, fail_after=fail_after)


def status(code: int, message: str = "", retry_after: float | None = None) -> Step:
    return Step("status", code=code, message=message or f"scripted error {code}", retry_after=retry_after)


def slow(seconds: float, text: str = "late answer") -> Step:
    """Answer only after `seconds` (or time out if the client's read timeout is shorter)."""
    return Step("slow", seconds=seconds, text=text)


def hang() -> Step:
    return Step("slow", seconds=float("inf"))


def garbage() -> Step:
    return Step("garbage")


ERROR_TYPES = {400: "invalid_request_error", 401: "authentication_error", 403: "permission_error", 404: "not_found_error",
               413: "request_too_large", 429: "rate_limit_error", 500: "api_error", 502: "api_error",
               503: "service_unavailable", 529: "overloaded_error"}

MODELS = {"fake-small": (0.3, 120.0, 8_000), "fake-large": (1.0, 40.0, 100_000)}      # ttft s, tokens/s, window


def error_response(code: int, message: str, retry_after: float | None = None) -> httpx.Response:
    headers = {"retry-after": str(retry_after)} if retry_after is not None else {}
    body = {"type": "error", "error": {"type": ERROR_TYPES.get(code, "api_error"), "message": message}}
    return httpx.Response(code, json=body, headers=headers)


def _sse(event: str, data: dict) -> bytes:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n".encode()


class FakeProvider:
    """A scripted provider. `steps` are used in order; the last one repeats when `repeat_last` is true."""

    def __init__(self, steps, clock: VirtualClock | None = None, api_key: str = "test-key", repeat_last: bool = True):
        self.steps = list(steps)
        self.clock = clock or VirtualClock()
        self.api_key, self.repeat_last = api_key, repeat_last
        self.requests: list[dict] = []          # every accepted request body, for assertions
        self.calls = 0                          # every HTTP call, including rejected ones

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handler)

    def _next_step(self) -> Step | None:
        if not self.steps:
            return None
        return self.steps.pop(0) if (len(self.steps) > 1 or not self.repeat_last) else self.steps[0]

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.calls += 1
        if request.url.path != "/v1/messages":
            return error_response(404, f"no such route {request.url.path}")
        if request.headers.get("x-api-key") != self.api_key:
            return error_response(401, "invalid x-api-key")
        try:
            body = json.loads(request.content)
        except ValueError:
            return error_response(400, "request body is not valid JSON")
        model = body.get("model")
        if model not in MODELS:
            return error_response(404, f"model {model!r} not found")
        if not body.get("messages") or not isinstance(body.get("max_tokens"), int) or body["max_tokens"] < 1:
            return error_response(400, "messages must be a non-empty list and max_tokens a positive integer")
        ttft, speed, window = MODELS[model]
        n_in = sum(estimate_tokens(m.get("content", "")) + 4 for m in body["messages"]) + estimate_tokens(body.get("system", ""))
        if n_in > window:
            return error_response(400, f"prompt is too long: {n_in} tokens > context window {window}")
        self.requests.append(body)

        step = self._next_step()
        if step is None:
            return error_response(500, "fake provider has no scripted steps")
        if step.kind == "status":
            return error_response(step.code, step.message, step.retry_after)
        if step.kind == "garbage":
            return httpx.Response(200, text="<html><body>Bad gateway</body></html>", headers={"content-type": "text/html"})
        if step.kind == "slow":
            read_timeout = request.extensions.get("timeout", {}).get("read")
            if read_timeout is not None and step.seconds >= read_timeout:
                self.clock.sleep(read_timeout)
                raise httpx.ReadTimeout("read timed out", request=request)
            self.clock.sleep(step.seconds)
            step = ok(step.text)

        text, stop = step.text, step.stop_reason
        if estimate_tokens(text) > body["max_tokens"]:                       # the cap cuts the reply off
            text, stop = text[: body["max_tokens"] * 4], "max_tokens"
        n_out = estimate_tokens(text)
        if body.get("stream"):
            return httpx.Response(200, headers={"content-type": "text/event-stream"},
                                  content=self._stream_body(model, n_in, text, stop, ttft, speed, step.fail_after))
        self.clock.sleep(ttft + n_out / speed)
        return httpx.Response(200, json={"id": f"msg_{self.calls:04d}", "model": model, "stop_reason": stop,
                                         "content": [{"type": "text", "text": text}],
                                         "usage": {"input_tokens": n_in, "output_tokens": n_out}})

    def _stream_body(self, model, n_in, text, stop, ttft, speed, fail_after):
        yield _sse("message_start", {"type": "message_start", "message": {"id": f"msg_{self.calls:04d}", "model": model,
                                                                             "usage": {"input_tokens": n_in, "output_tokens": 0}}})
        self.clock.sleep(ttft)
        chunks = [text[i:i + 8] for i in range(0, len(text), 8)] or [""]
        for i, chunk in enumerate(chunks):
            if fail_after is not None and i >= fail_after:
                yield _sse("error", {"type": "error", "error": {"type": "overloaded_error", "message": "stream interrupted"}})
                return
            self.clock.sleep(len(chunk) / 4 / speed)
            yield _sse("content_block_delta", {"type": "content_block_delta", "delta": {"type": "text_delta", "text": chunk}})
        yield b": keep-alive comment\n\n"
        yield _sse("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop}, "usage": {"output_tokens": estimate_tokens(text)}})
        yield _sse("message_stop", {"type": "message_stop"})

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
